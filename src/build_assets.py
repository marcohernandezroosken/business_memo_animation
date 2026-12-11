"""Bouwt alle assets volgens assets.toml naar build/assets.

    python src/build_assets.py                 # alles
    python src/build_assets.py --board FOTO    # stijlbord: één foto in alle stijlen, om te kiezen
"""
from __future__ import annotations

import argparse
import tomllib
from pathlib import Path

import ai_beelden
import brand
import fluent
import illustrations
import icons
import make_chart
from stylize import STYLES, stylize

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "build" / "assets"


def build(manifest: Path = ROOT / "assets.toml") -> None:
    cfg = tomllib.loads(manifest.read_text(encoding="utf-8"))
    print("vectoren ...")
    illustrations.write_all()
    if brand.ASSET_STYLE == "fluent":
        print("Fluent-emoji ...")
        fluent.write_all()
    print("grafiek ...")
    make_chart.main()
    for grp in cfg.get("icon", []):
        for n in grp["names"]:
            out = A / "icons" / f"{n}{grp.get('suffix', '')}.png"
            icons.icon_png(n, out, grp.get("colors", "ink,heat"), grp.get("weight", "duotone"))
        print(f"iconen: {', '.join(grp['names'])}")
    cache: dict = {}
    for p in cfg.get("photo", []):
        src = p["source"]
        if not src.startswith("skimage:"):
            src = str((ROOT / src).resolve())
        out = stylize(src, A / f"{p['name']}.png", p.get("style", "flat"), p.get("colors", "ink,cold,tint"),
                      p.get("background", "auto"), p.get("detail", 0.5), p.get("sticker", 0),
                      svg=p.get("svg", False), mask_cache=cache)
        vec = A / f"{p['name']}.svg"
        if vec.exists():  # foto vervangt de vector: video gebruikt dan de PNG
            vec.unlink()
        print(f"foto: {p['name']} ({p.get('style', 'flat')}) -> {out.relative_to(ROOT)}")
    _ai()  # als laatste: AI-beelden vervangen standaardbeelden met hetzelfde id


def _ai():
    print("AI-beelden uit beelden/ ...")
    if not ai_beelden.process():
        print("  (nog geen beelden in beelden/; standaardbeelden worden gebruikt)")


def board(src: str, colors: str = "ink,cold,tint") -> Path:
    """Zet één bron in elke stijl en plakt de resultaten naast elkaar."""
    from PIL import Image

    outdir = A / "board"
    cache: dict = {}
    paths = [stylize(src, outdir / f"{s}.png", s, colors, "auto", 0.4, mask_cache=cache) for s in STYLES]
    ims = [Image.open(p).convert("RGBA") for p in paths]
    h = 420
    ims = [i.resize((max(1, int(i.width * h / i.height)), h)) for i in ims]
    sheet = Image.new("RGBA", (sum(i.width for i in ims) + 40 * (len(ims) + 1), h + 80), "white")
    x = 40
    for i in ims:
        sheet.alpha_composite(i, (x, 40))
        x += i.width + 40
    out = ROOT / "build" / "stijlbord.png"
    sheet.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", metavar="FOTO", help="stijlbord maken van één foto (of skimage:chelsea)")
    ap.add_argument("--colors", default="ink,cold,tint")
    a = ap.parse_args()
    print(board(a.board, a.colors) if a.board else build() or "klaar")
