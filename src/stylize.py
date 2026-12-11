"""Foto of AI-beeld omzetten naar een asset in de huisstijl: transparante PNG.

Werkt op stockfoto's (Unsplash, Pexels, eigen foto's) en op beelden uit
Microsoft 365 Copilot. Stappen:

1. achtergrond weg     rembg (AI-model, lokaal) | plain (egale achtergrond) | grabcut | none
2. stijl toepassen     flat   : 2 of 3 vlakke huiskleuren (posterize met k-means)
                       ink    : handgetekende inktlijn met één vlakke tint eronder
                       line   : alleen de inktlijn
                       duotone: grijswaarden tussen twee huiskleuren
3. afwerken            bijsnijden, optionele witte 'sticker'-rand, PNG met alfakanaal
                       (optioneel ook een SVG via vtracer: echt vectorbeeld)

Voorbeelden:
    python src/stylize.py foto.jpg -o build/assets/kat.png --style flat
    python src/stylize.py foto.jpg -o kat.png --style ink --colors ink,heat,tint --sticker
    python src/stylize.py copilot.png -o kat.png --bg plain --style flat --colors ink,cold
"""
from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

import brand as b

# ------------------------------------------------------------------ kleuren
def palette(names: str | list[str]) -> list[str]:
    """'ink,heat,tint' of '#112233,#..' -> lijst hexkleuren (namen uit brand.py)."""
    items = names.split(",") if isinstance(names, str) else names
    out = []
    for n in items:
        n = n.strip()
        out.append(n if n.startswith("#") else getattr(b, n.upper()))
    return out


def hex2bgr(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], dtype=np.float32)


def luminance(h: str) -> float:
    r, g, bl = (int(h.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * bl


# ------------------------------------------------------------------ achtergrond
def mask_rembg(img: np.ndarray, model: str = "isnet-general-use") -> np.ndarray:
    from rembg import new_session, remove

    rgba = remove(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), session=new_session(model))
    return np.asarray(rgba)[:, :, 3]


def mask_plain(img: np.ndarray, tol: float = 28.0) -> np.ndarray:
    """Voor beelden op een egale achtergrond (typisch voor AI-beelden):
    alles wat vanaf de rand bereikbaar is én op de randkleur lijkt, gaat weg."""
    h, w = img.shape[:2]
    border = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]]).astype(np.float32)
    bg = np.median(border, axis=0)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    bg_lab = cv2.cvtColor(bg.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)[0, 0]
    similar = (np.linalg.norm(lab - bg_lab, axis=2) < tol).astype(np.uint8)
    # alleen achtergrond die met de rand verbonden is (witte vlakken binnenin blijven)
    n, labels = cv2.connectedComponents(similar, connectivity=4)
    edge_ids = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])))
    bgmask = np.isin(labels, [i for i in edge_ids if i != 0] or [-1]) & (similar == 1)
    fg = (~bgmask).astype(np.uint8) * 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return _largest(fg)


def mask_grabcut(img: np.ndarray, inset: float = 0.04) -> np.ndarray:
    h, w = img.shape[:2]
    rect = (int(w * inset), int(h * inset), int(w * (1 - 2 * inset)), int(h * (1 - 2 * inset)))
    m = np.zeros((h, w), np.uint8)
    cv2.grabCut(img, m, rect, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    return _largest(np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8))


def get_mask(img: np.ndarray, method: str) -> np.ndarray:
    if method == "none":
        return np.full(img.shape[:2], 255, np.uint8)
    if method == "plain":
        return mask_plain(img)
    if method == "grabcut":
        return mask_grabcut(img)
    if method in ("rembg", "auto"):
        try:
            return mask_rembg(img)
        except Exception as e:  # geen model/internet op de werklaptop: val terug
            if method == "rembg":
                raise
            print(f"  rembg niet beschikbaar ({type(e).__name__}); terugval naar plain/grabcut")
            border = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]]).astype(np.float32)
            return mask_plain(img) if border.std(axis=0).mean() < 12 else mask_grabcut(img)
    raise ValueError(method)


def _largest(mask: np.ndarray) -> np.ndarray:
    n, labels, stats, _ = cv2.connectedComponentsWithStats((mask > 127).astype(np.uint8))
    if n <= 1:
        return mask
    keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    out = np.where(labels == keep, 255, 0).astype(np.uint8)
    # gaten dichten
    cnts, _ = cv2.findContours(out, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(out, cnts, -1, 255, -1)
    return out


# ------------------------------------------------------------------ stijlen
def style_flat(img, mask, colors, detail=0.5):
    """Posterize naar len(colors) vlakke kleuren; donker->donkerste huiskleur."""
    k = len(colors)
    sp, sr = int(6 + 10 * (1 - detail)), int(18 + 30 * (1 - detail))
    smooth = img
    for _ in range(2):
        smooth = cv2.bilateralFilter(smooth, 9, 50, 7)
    smooth = cv2.pyrMeanShiftFiltering(smooth, sp, sr)
    lab = cv2.cvtColor(smooth, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    sel = mask.reshape(-1) > 127
    _, lbl, centers = cv2.kmeans(lab[sel], k, None,
                                 (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5),
                                 5, cv2.KMEANS_PP_CENTERS, )
    order = np.argsort(centers[:, 0])                     # op lichtheid
    pal = sorted(colors, key=luminance)                    # huiskleuren op lichtheid
    rank = np.empty(k, int); rank[order] = np.arange(k)
    labels = np.zeros(lab.shape[0], np.uint8); labels[sel] = rank[lbl.ravel()]
    labels = smooth_labels(labels.reshape(mask.shape), k, sigma=1.5 + 3.5 * (1 - detail))
    out = np.zeros_like(img, np.float32)
    for i, c in enumerate(pal):
        out[labels == i] = hex2bgr(c)
    return out.astype(np.uint8)


def smooth_labels(labels, k, sigma=3.0):
    """Vloeiende vlakken: elk kleurvlak vervagen en per pixel het sterkste kiezen.
    Geeft ronde, 'gesneden' randen in plaats van pixelige spikkels."""
    stack = np.stack([cv2.GaussianBlur((labels == i).astype(np.float32), (0, 0), sigma) for i in range(k)])
    return np.argmax(stack, axis=0).astype(np.uint8)


def xdog(gray, sigma=1.2, k=1.6, p=22.0, eps=-0.05, phi=12.0):
    """eXtended Difference of Gaussians: geeft een inkt/potloodlijn met dikte-variatie."""
    g = gray.astype(np.float32) / 255.0
    g1 = cv2.GaussianBlur(g, (0, 0), sigma)
    g2 = cv2.GaussianBlur(g, (0, 0), sigma * k)
    d = (1 + p) * g1 - p * g2
    e = np.where(d >= eps, 1.0, 1.0 + np.tanh(phi * (d - eps)))
    return np.clip(e, 0, 1)  # 1 = papier, 0 = inkt


def wobble(img, amount=2.2, scale=40, seed=7):
    """Laagfrequente vervorming: rechte lijnen gaan iets 'met de hand' lopen."""
    h, w = img.shape[:2]
    rng = np.random.default_rng(seed)
    small = (max(2, w // scale), max(2, h // scale))
    dx = cv2.resize(rng.standard_normal(small[::-1]).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    dy = cv2.resize(rng.standard_normal(small[::-1]).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(img, xs + dx * amount, ys + dy * amount, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def style_ink(img, mask, colors, detail=0.5, fill=True):
    """Inktlijn (donkerste kleur) over een vlakke tint (overige kleuren)."""
    pal = sorted(colors, key=luminance)
    ink = hex2bgr(pal[0])
    gray = cv2.bilateralFilter(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 9, 40, 9)
    lines = xdog(gray, sigma=0.9 + 0.8 * (1 - detail))
    lines = cv2.morphologyEx((lines * 255).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
    lines = wobble(lines).astype(np.float32) / 255.0
    # contour van het onderwerp als doorlopende lijn
    edge = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
    lines = np.minimum(lines, 1 - wobble(edge).astype(np.float32) / 255.0)
    if fill and len(pal) >= 2:
        base = style_flat(img, mask, pal[1:], detail=0.2).astype(np.float32)
    else:
        base = np.ones_like(img, np.float32) * 255
    a = lines[..., None]
    return (base * a + ink * (1 - a)).astype(np.uint8)


def style_duotone(img, mask, colors, detail=0.5):
    pal = sorted(colors, key=luminance)
    dark, light = hex2bgr(pal[0]), hex2bgr(pal[-1])
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g).astype(np.float32)[..., None] / 255.0
    return (dark * (1 - g) + light * g).astype(np.uint8)


STYLES = {"flat": style_flat, "ink": style_ink, "line": lambda i, m, c, d: style_ink(i, m, c, d, fill=False),
          "duotone": style_duotone}


# ------------------------------------------------------------------ afwerking
def finish(rgb, mask, pad=24, sticker=0, feather=1.2):
    alpha = mask.astype(np.float32)
    if feather:
        alpha = cv2.GaussianBlur(alpha, (0, 0), feather)
    if sticker:
        grown = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * sticker + 1,) * 2))
        grown = cv2.GaussianBlur(grown.astype(np.float32), (0, 0), feather or 0.8)
        white = np.full_like(rgb, 255)
        a = (alpha / 255.0)[..., None]
        rgb = (rgb * a + white * (1 - a)).astype(np.uint8)
        alpha = grown
    rgba = np.dstack([rgb, alpha.clip(0, 255).astype(np.uint8)])
    ys, xs = np.where(rgba[..., 3] > 8)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = rgba[y0:y1, x0:x1]
    return cv2.copyMakeBorder(rgba, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))


def load(src: str) -> np.ndarray:
    if src.startswith("skimage:"):  # ingebouwde CC0-voorbeeldfoto's, handig om te testen
        import skimage.data
        return cv2.cvtColor(getattr(skimage.data, src.split(":", 1)[1])(), cv2.COLOR_RGB2BGR)
    img = cv2.imread(src, cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit(f"Kan {src} niet lezen")
    return img


def stylize(src: str, out: Path, style="flat", colors="ink,cold,tint", bg="auto", detail=0.5,
            sticker=0, max_side=1400, svg=False, mask_cache: dict | None = None) -> Path:
    img = load(src)
    s = max_side / max(img.shape[:2])
    if s < 1:
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    key = (src, bg, img.shape)
    if mask_cache is not None and key in mask_cache:
        mask = mask_cache[key]
    else:
        mask = get_mask(img, bg)
        if mask_cache is not None:
            mask_cache[key] = mask
    mask = (mask > 127).astype(np.uint8) * 255
    rgb = STYLES[style](img, mask, palette(colors), detail)
    rgba = finish(rgb, mask, sticker=sticker)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), rgba)
    if svg:
        import vtracer
        vtracer.convert_image_to_svg_py(str(out), str(out.with_suffix(".svg")), colormode="color",
                                        filter_speckle=10, color_precision=6, mode="spline")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="pad naar foto, of skimage:chelsea voor een testfoto")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--style", choices=STYLES, default="flat")
    ap.add_argument("--colors", default="ink,cold,tint", help="namen uit brand.py of hexcodes, 2 of 3 stuks")
    ap.add_argument("--bg", choices=["auto", "rembg", "plain", "grabcut", "none"], default="auto")
    ap.add_argument("--detail", type=float, default=0.5, help="0 = grof en rustig, 1 = veel detail")
    ap.add_argument("--sticker", type=int, default=0, help="breedte witte rand in px (0 = geen)")
    ap.add_argument("--svg", action="store_true", help="ook een SVG maken met vtracer")
    a = ap.parse_args()
    print(stylize(a.src, a.out, a.style, a.colors, a.bg, a.detail, a.sticker, svg=a.svg))


if __name__ == "__main__":
    main()
