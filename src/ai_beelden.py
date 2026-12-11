"""AI-beelden via Microsoft 365 Copilot: prompts maken, binnengekomen beelden controleren
en verwerken tot assets voor deck en video.

    python src/ai_beelden.py prompts   # build/prompts.html + build/prompts.md
    python src/ai_beelden.py check     # welke beelden staan in beelden/, welke ontbreken
    python src/ai_beelden.py process   # beelden/ -> build/assets/<id>.png

De bestandsnaam hoeft niet exact te zijn: alles in beelden/ dat met het id begint telt
(cat_cold.png, cat_cold-2.jpg, cat_cold v3.webp). Bij meerdere kandidaten wint de nieuwste.
"""
from __future__ import annotations

import html
import json
import sys
import tomllib
from pathlib import Path

import brand as b

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "beeldplan.toml"
INBOX = ROOT / "beelden"
ASSETS = ROOT / "build" / "assets"
EXT = {".png", ".jpg", ".jpeg", ".webp"}


def load_plan(path: Path = PLAN) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def _clean(s: str) -> str:
    return " ".join(s.split())


def prompt_for(plan: dict, item: dict, first: bool) -> str:
    st = plan["stijl"]
    colours = {"INK": b.INK, "ACCENT": b.HEAT, "COLD": b.COLD, "TINT": b.TINT}
    parts = [] if first else [st.get("vervolg", "")]
    parts.append(_clean(item["onderwerp"]))
    parts.append(_clean(st.get(item["soort"], "")))
    parts.append(_clean(st["tekst"]).format(**colours))
    fmt = item.get("formaat", "1:1")
    parts.append("Landscape format, 16:9." if fmt == "16:9" else "Square format, 1:1.")
    return " ".join(p for p in parts if p)


def find(item_id: str) -> Path | None:
    if not INBOX.exists():
        return None
    cands = [p for p in INBOX.iterdir()
             if p.suffix.lower() in EXT and p.stem.lower().startswith(item_id.lower())
             and not p.stem.lower()[len(item_id):][:1].isalnum()]  # cat_cold ≠ cat_coldbrew
    return max(cands, key=lambda p: p.stat().st_mtime) if cands else None


# ------------------------------------------------------------------ prompts
def write_prompts() -> tuple[Path, Path]:
    plan = load_plan()
    items = plan["beeld"]
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    rows = []
    md = ["# Prompts voor Microsoft 365 Copilot", "",
          "Plak de prompts in deze volgorde in **één** Copilot-gesprek. Sla elk beeld op in "
          "`beelden/` onder de genoemde naam. Daarna: `python run.py check`.", ""]
    for i, it in enumerate(items):
        p = prompt_for(plan, it, first=(i == 0))
        have = find(it["id"])
        rows.append({"id": it["id"], "soort": it["soort"], "gebruik": it.get("gebruik", ""),
                     "prompt": p, "bestand": f"beelden/{it['id']}.png", "aanwezig": bool(have)})
        md += [f"## {i + 1}. {it['id']} ({'aanwezig' if have else 'nog maken'})", "",
               f"*Opslaan als:* `beelden/{it['id']}.png` · *Gebruik:* {it.get('gebruik', '')}", "",
               "```text", p, "```", ""]
    (out / "prompts.md").write_text("\n".join(md), encoding="utf-8")
    page = (ROOT / "src" / "templates" / "prompts.html").read_text(encoding="utf-8")
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    (out / "prompts.html").write_text(page.replace("/*DATA*/[]", data), encoding="utf-8")
    return out / "prompts.html", out / "prompts.md"


# ------------------------------------------------------------------ check
def check(verbose: bool = True) -> list[str]:
    plan = load_plan()
    missing = []
    for it in plan["beeld"]:
        f = find(it["id"])
        if not f:
            missing.append(it["id"])
        if verbose:
            mark = "OK " if f else "-- "
            where = f.relative_to(ROOT) if f else f"ontbreekt (beelden/{it['id']}.png)"
            print(f"  {mark} {it['id']:20s} {it['soort']:7s} {where}")
    if verbose:
        n = len(plan["beeld"])
        print(f"\n  {n - len(missing)} van {n} beelden aanwezig."
              + ("" if not missing else " Ontbrekende beelden vallen terug op de standaardbeelden."))
    return missing


# ------------------------------------------------------------------ verwerken
def process() -> list[str]:
    """Verwerkt aanwezige beelden naar build/assets. Geeft de verwerkte id's terug."""
    import cv2
    import numpy as np
    from PIL import Image

    from stylize import finish, get_mask

    plan = load_plan()
    ASSETS.mkdir(parents=True, exist_ok=True)
    done = []
    for it in plan["beeld"]:
        src = find(it["id"])
        out = ASSETS / f"{it['id']}.png"
        if not src:
            if it["soort"] == "scene":  # verouderde scène niet laten hangen
                out.unlink(missing_ok=True)
            continue
        im = Image.open(src).convert("RGB")
        if it["soort"] == "scene":
            im = cover(im, 16 / 9 if it.get("formaat") == "16:9" else 1.0)
            im.save(out)
        else:
            bgr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
            s = 1600 / max(bgr.shape[:2])
            if s < 1:
                bgr = cv2.resize(bgr, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            mask = get_mask(bgr, it.get("uitknippen", "auto"))
            rgba = finish(bgr, (mask > 127).astype(np.uint8) * 255, pad=8)
            cv2.imwrite(str(out), rgba)
        (ASSETS / f"{it['id']}.svg").unlink(missing_ok=True)  # video gebruikt dan deze PNG
        done.append(it["id"])
        print(f"  verwerkt: {it['id']:20s} <- {src.name}")
    # warme laptop afleiden als alleen de koude er is
    if "laptop_cold" in done and "laptop_warm" not in done:
        warm_from_cold(ASSETS / "laptop_cold.png", ASSETS / "laptop_warm.png")
        (ASSETS / "laptop_warm.svg").unlink(missing_ok=True)
        print("  afgeleid: laptop_warm (oranje gloed op laptop_cold)")
    return done


def cover(im, ratio: float):
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio)
        return im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    nh = int(w / ratio)
    return im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))


def warm_from_cold(src: Path, out: Path):
    from PIL import Image, ImageFilter

    im = Image.open(src).convert("RGBA")
    a = im.split()[3]
    tint = Image.new("RGBA", im.size, (255, 120, 50, 0))
    tint.putalpha(a.point(lambda v: int(v * 0.45)))
    halo = Image.new("RGBA", im.size, (255, 176, 102, 0))
    halo.putalpha(a.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.6)))
    res = Image.new("RGBA", im.size, (0, 0, 0, 0))
    res.alpha_composite(halo)
    res.alpha_composite(im)
    res.alpha_composite(tint)
    res.save(out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "prompts":
        h, m = write_prompts()
        print(f"{h.relative_to(ROOT)}  (open in de browser)\n{m.relative_to(ROOT)}")
    elif cmd == "process":
        process()
    else:
        check()
