"""Assets in de stijl van Microsoft Fluent Emoji 3D (MIT-licentie).

De bron-SVG's staan in assets_lib/fluent-emoji/ (meegeleverd, geen download nodig).
Wat niet als emoji bestaat, wordt uit Fluent-onderdelen samengesteld:

- laptop_cold / laptop_warm : het onderstel van de Fluent-laptop zonder scherm en
                              toetsen = een dichtgeklapte laptop; warm krijgt een oranje gloed
- cat_cold                  : de Fluent-kat (staand)
- cat_sleeping              : dezelfde kat zonder poten ('broodhouding') met gesloten oog
- thermo_cold / thermo_warm : thermometer met sneeuwvlok of vlam
- fl_*                      : losse emoji voor stappen en kolommen

Extra emoji toevoegen: zet de naam in EXTRA en draai
    python src/fluent.py --fetch naam1 naam2
(eenmalig, haalt het Iconify-pakket @iconify-json/fluent-emoji van npm).
Namen zoeken: https://icon-sets.iconify.design/fluent-emoji/
"""
from __future__ import annotations

import argparse
import io
import json
import re
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "assets_lib" / "fluent-emoji"
ASSETS = ROOT / "build" / "assets"
LAPTOP_PARTS = {3, 4}
LAPTOP_VB = (1.9, 19.6, 28.2, 10.7)
LAPTOP_GLOW_Y = 24.4
LAPTOP_SQUASH = 0.62
NPM = "https://registry.npmjs.org/@iconify-json/fluent-emoji/-/fluent-emoji-1.2.7.tgz"

EXTRA = ["high-voltage", "wrench", "balance-scale", "electric-plug", "gear", "fire", "zzz",
         "snowflake", "thermometer", "house", "light-bulb", "check-mark-button", "bar-chart",
         "chart-increasing", "warning", "stopwatch", "money-bag", "cold-face", "hot-face"]


# ------------------------------------------------------------------ bronnen
def raw(name: str) -> str:
    p = LIB / f"{name}.svg"
    if not p.exists():
        raise SystemExit(f"'{name}' ontbreekt in {LIB}. Haal op met: python src/fluent.py --fetch {name}")
    return p.read_text(encoding="utf-8")


def fetch(names: list[str]) -> None:
    print("Iconify fluent-emoji van npm halen (eenmalig, ca. 20 MB) ...")
    data = urllib.request.urlopen(NPM, timeout=120).read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        icons = json.load(tf.extractfile("package/icons.json"))
    LIB.mkdir(parents=True, exist_ok=True)
    for n in names:
        ic = icons["icons"].get(n)
        if not ic:
            print(f"  niet gevonden: {n}")
            continue
        w, h = ic.get("width", icons.get("width", 32)), ic.get("height", icons.get("height", 32))
        (LIB / f"{n}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">{ic["body"]}</svg>', encoding="utf-8")
        print(f"  {n}")


def body(name: str, prefix: str) -> str:
    """Inhoud van een emoji-SVG met unieke id's, zodat emoji te combineren zijn."""
    s = raw(name)
    s = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", s)
    ids = set(re.findall(r'id="([^"]+)"', s))
    for i in sorted(ids, key=len, reverse=True):
        s = re.sub(rf'(id="|url\(#|href="#){re.escape(i)}(["\)])', rf"\g<1>{prefix}{i}\2", s)
    return s


def svg(w: float, h: float, inner: str, vb: str | None = None) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{inner}</svg>')


def place(name: str, x: float, y: float, size: float, prefix: str) -> str:
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 32 32">{body(name, prefix)}</svg>'


def _edit(name: str, keep=None, drop=()):
    """Emoji als lxml-boom; houdt alleen onderdelen `keep` (of laat `drop` weg).
    Onderdelen zijn de kinderen van de hoofdgroep (defs niet meegeteld). De
    hoofdgroep zelf blijft staan, want die draagt o.a. fill="none"."""
    from lxml import etree

    root = etree.fromstring(raw(name).encode())
    g = [k for k in root if etree.QName(k).localname != "defs"][0]
    parts = [k for k in g if etree.QName(k).localname != "defs"]
    for i, k in enumerate(parts):
        if (keep is not None and i not in keep) or i in drop:
            g.remove(k)
    return root, g


def _str(root) -> str:
    from lxml import etree

    return etree.tostring(root).decode()


SVGNS = "http://www.w3.org/2000/svg"


# ------------------------------------------------------------------ samengesteld
def laptop(warm: bool) -> str:
    """Dichtgeklapte laptop: alleen onderstel en voorrand van de Fluent-laptop."""
    from lxml import etree

    root, g = _edit("laptop", keep=LAPTOP_PARTS)
    if warm:
        lid = [k for k in g if etree.QName(k).localname != "defs"][0]
        target = lid if lid.get("fill") else next((e for e in lid.iter() if e.get("fill")), lid)
        target.set("fill", "url(#warmlid)")
        g.append(etree.fromstring(
            f'<g xmlns="{SVGNS}"><defs><linearGradient id="warmlid" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#ffb36b"/><stop offset="1" stop-color="#ff5a1f"/></linearGradient>'
            '<radialGradient id="warmglow" cx=".5" cy=".5" r=".5">'
            '<stop offset="0" stop-color="#fff1c2" stop-opacity=".9"/>'
            '<stop offset="1" stop-color="#fff1c2" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse cx="16" cy="{LAPTOP_GLOW_Y}" rx="6" ry="1.2" fill="url(#warmglow)"/></g>'))
    x, y, w, h = LAPTOP_VB
    root.set("viewBox", f"{x} {y} {w} {h}")
    root.set("width", str(round(w * 40)))
    root.set("height", str(round(h * 40 * LAPTOP_SQUASH)))
    root.set("preserveAspectRatio", "none")  # iets platter: leest meer als een dichte laptop
    return _str(root)


def cat(sleeping: bool) -> str:
    """Fluent-kat; slapend = zonder poten (broodhouding) en met gesloten oog."""
    if not sleeping:
        return raw("cat")
    from lxml import etree

    legs = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 30, 31, 32, 34}
    eye = {36, 37, 38}
    root, g = _edit("cat", drop=legs | eye)
    root.insert(0, etree.fromstring(f'<defs xmlns="{SVGNS}"><clipPath id="loaf">'
                                    '<path d="M0 0 H32 V22.2 Q16 23.6 0 22.2 Z"/></clipPath></defs>'))
    wrap = etree.SubElement(root, f"{{{SVGNS}}}g", {"clip-path": "url(#loaf)"})
    wrap.append(g)
    root.append(etree.fromstring(
        f'<path xmlns="{SVGNS}" d="M5.4 12.2 q0.8 0.9 1.7 0" stroke="#3d2a1e" stroke-width="0.45" '
        'fill="none" stroke-linecap="round"/>'))
    root.set("viewBox", "1.6 2.4 28.8 21.6")
    root.set("width", "288")
    root.set("height", "216")
    return _str(root)


def thermo(warm: bool) -> str:
    sub = "fire" if warm else "snowflake"
    return svg(64, 64, place("thermometer", 0, 0, 52, "t") + place(sub, 34, 34, 28, "s"), vb="0 0 64 64")


def write_all(scale_px: int = 1200) -> dict[str, Path]:
    import cairosvg

    ASSETS.mkdir(parents=True, exist_ok=True)
    out: dict[str, Path] = {}
    slots = {
        "laptop_cold": (laptop(False), 1400),
        "laptop_warm": (laptop(True), 1400),
        "cat_cold": (cat(False), 900),
        "cat_sleeping": (cat(True), 1000),
        "thermo_cold": (thermo(False), 600),
        "thermo_warm": (thermo(True), 600),
        "snowflake": (raw("snowflake"), 300),
    }
    for name, (s, w) in slots.items():
        p = ASSETS / f"{name}.png"
        cairosvg.svg2png(bytestring=s.encode(), write_to=str(p), output_width=w)
        if name.startswith("cat_"):  # de Fluent-kat kijkt naar links; gespiegeld kijkt hij naar de laptop
            from PIL import Image, ImageOps

            ImageOps.mirror(Image.open(p)).save(p)
        (ASSETS / f"{name}.svg").unlink(missing_ok=True)  # video gebruikt dan de PNG
        out[name] = p
    (ASSETS / "icons").mkdir(exist_ok=True)
    for n in EXTRA:
        if (LIB / f"{n}.svg").exists():
            p = ASSETS / "icons" / f"fl_{n}.png"
            cairosvg.svg2png(bytestring=raw(n).encode(), write_to=str(p), output_width=512)
            out[f"fl_{n}"] = p
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", nargs="+", metavar="NAAM")
    a = ap.parse_args()
    if a.fetch:
        fetch(a.fetch)
    else:
        for k, v in write_all().items():
            print(f"{k:16s} -> {v.relative_to(ROOT)}")
