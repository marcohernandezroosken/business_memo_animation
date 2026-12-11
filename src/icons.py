"""Phosphor-iconen (MIT) ophalen en in de huiskleuren als PNG zetten.

Phosphor heeft een 'duotone'-variant: een lijn plus een lichte vlakvulling.
Die twee lagen krijgen hier elk een huiskleur, zodat iconen dezelfde
2-kleurenlogica volgen als de rest van het deck.

Het pakket wordt één keer van het npm-register gedownload (geen Node nodig)
en lokaal bewaard in vendor/phosphor. Lukt downloaden niet op de werklaptop,
kopieer dan de map `assets/` uit het npm-pakket @phosphor-icons/core handmatig
naar vendor/phosphor/assets.

    python src/icons.py cat laptop thermometer-hot --colors ink,heat
"""
from __future__ import annotations

import argparse
import io
import re
import tarfile
import urllib.request
from pathlib import Path

import brand as b
from stylize import palette

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "phosphor"
VERSION = "2.1.1"
URL = f"https://registry.npmjs.org/@phosphor-icons/core/-/core-{VERSION}.tgz"


def ensure() -> Path:
    assets = VENDOR / "assets"
    if assets.exists():
        return assets
    print(f"Phosphor {VERSION} downloaden van npm ...")
    data = urllib.request.urlopen(URL, timeout=60).read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for m in tf.getmembers():
            if m.isfile() and (m.name.startswith("package/assets/") or m.name == "package/LICENSE"):
                rel = Path(m.name).relative_to("package")
                if ".." in rel.parts:
                    continue
                out = VENDOR / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(tf.extractfile(m).read())
    return assets


def recolor(svg: str, line: str, fill: str, fill_opacity: float = 1.0) -> str:
    # duotone: het vlak heeft opacity="0.2", de lijn heeft geen attribuut
    svg = svg.replace('fill="currentColor"', f'fill="{line}"')
    return re.sub(r'opacity="0\.2"', f'fill="{fill}" fill-opacity="{fill_opacity}"', svg)


def icon_png(name: str, out: Path, colors="ink,heat", weight="duotone", size=512) -> Path:
    import cairosvg

    assets = ensure()
    fname = f"{name}-{weight}.svg" if weight != "regular" else f"{name}.svg"
    src = assets / weight / fname
    if not src.exists():
        raise SystemExit(f"Icoon '{name}' niet gevonden; zie https://phosphoricons.com voor namen")
    pal = palette(colors)
    line, fill = pal[0], pal[1] if len(pal) > 1 else pal[0]
    svg = recolor(src.read_text(), line, fill)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".svg").write_text(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out), output_width=size, output_height=size)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="+")
    ap.add_argument("--colors", default="ink,heat", help="lijnkleur,vlakkleur (namen uit brand.py of hex)")
    ap.add_argument("--weight", default="duotone", choices=["thin", "light", "regular", "bold", "fill", "duotone"])
    ap.add_argument("--outdir", default=str(ROOT / "build" / "assets" / "icons"))
    a = ap.parse_args()
    for n in a.names:
        print(icon_png(n, Path(a.outdir) / f"{n}.png", a.colors, a.weight))


if __name__ == "__main__":
    main()
