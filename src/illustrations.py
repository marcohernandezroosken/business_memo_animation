"""Eenvoudige vectorillustraties, met de hand in SVG geschreven.

Alles hier is eigen werk (geen externe assets), dus vrij te gebruiken.
Elke functie geeft een SVG-string terug; `write_all()` schrijft ze als
.svg én .png naar build/assets. De deck-bouwer en de Manim-animatie
gebruiken exact dezelfde bestanden, zodat alles één beeldtaal heeft.
"""
from __future__ import annotations

from pathlib import Path

import brand as b

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "build" / "assets"


def _svg(w: int, h: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">{body}</svg>'
    )


# Stijl: rustige pictogrammen. Silhouetten zonder gezicht, één inktkleur,
# één accent en één lichte tint. Geen glans, geen cartoon-uitdrukkingen.

# ---------------------------------------------------------------- laptop
def laptop(warm: float = 0.0) -> str:
    """Dichtgeklapte laptop, licht van bovenaf gezien. warm: 0 = idle, 1 = CPU OverHeat."""
    lid = b.HEAT if warm >= 0.5 else b.TINT
    shine = b.WARM_TINT if warm >= 0.5 else "#ffffff"
    body = f"""
      <ellipse cx="180" cy="110" rx="172" ry="6" fill="{b.INK}" fill-opacity=".10"/>
      <path d="M10 88 L350 88 L350 98 Q350 104 344 104 L16 104 Q10 104 10 98 Z" fill="{b.INK}"/>
      <path d="M34 34 L326 34 Q333 34 335 41 L350 88 L10 88 L25 41 Q27 34 34 34 Z"
            fill="{lid}" stroke="{b.INK}" stroke-width="4" stroke-linejoin="round"/>
      <path d="M40 44 L320 44" stroke="{shine}" stroke-width="4" stroke-linecap="round" stroke-opacity=".8"/>
      <rect x="156" y="92" width="48" height="4" rx="2" fill="{b.PAPER}" fill-opacity=".35"/>
    """
    return _svg(360, 116, body)


# ---------------------------------------------------------------- katten
CAT_SIT = (
    # lijf: van achter (links) via rug naar borst en voorpoten
    "M52 250 C 34 214, 38 150, 92 120 C 104 113, 118 110, 128 112 "
    "C 152 128, 170 168, 152 204 C 146 220, 150 238, 156 250 Z "
    # kop
    "M128 44 C 152 44, 170 60, 170 82 C 170 92, 178 96, 178 102 C 178 110, 168 112, 160 112 "
    "C 150 122, 126 124, 112 114 C 96 104, 92 84, 98 66 L 92 26 L 116 46 C 120 45, 124 44, 128 44 Z "
    "M140 46 L 152 18 L 160 54 Z"
)


def cat_cold() -> str:
    """Zittende kat (silhouet, profiel naar rechts), ietwat ineengedoken."""
    body = f"""
      <ellipse cx="104" cy="252" rx="78" ry="6" fill="{b.INK}" fill-opacity=".10"/>
      <path d="M58 246 C 18 246, 8 214, 30 196" stroke="{b.PAPER}" stroke-width="22" fill="none" stroke-linecap="round"/>
      <path d="M58 246 C 18 246, 8 214, 30 196" stroke="{b.INK}" stroke-width="13" fill="none" stroke-linecap="round"/>
      <path d="{CAT_SIT}" fill="{b.INK}" fill-rule="nonzero"/>
    """
    return _svg(200, 262, body)


def cat_sleeping() -> str:
    """Opgekrulde, slapende kat (silhouet) die precies op de laptop past."""
    body = f"""
      <ellipse cx="138" cy="100" rx="112" ry="50" fill="{b.INK}"/>
      <path d="M200 74 C 214 58, 248 56, 262 74 C 276 92, 270 122, 246 132 C 222 140, 196 128, 192 106 Z" fill="{b.INK}"/>
      <path d="M206 76 L 212 38 L 236 62 Z M 246 60 L 266 34 L 270 78 Z" fill="{b.INK}" stroke="{b.INK}"
            stroke-width="4" stroke-linejoin="round"/>
      <path d="M62 142 C 120 162, 200 158, 236 130" stroke="{b.PAPER}" stroke-width="26" fill="none" stroke-linecap="butt"/>
      <path d="M62 142 C 120 162, 200 158, 236 130" stroke="{b.INK}" stroke-width="15" fill="none" stroke-linecap="round"/>
      <path d="M218 98 q8 6 16 0 M244 96 q8 6 16 0" stroke="{b.PAPER}" stroke-width="3.5" fill="none" stroke-linecap="round"/>
    """
    return _svg(290, 170, body)


# ---------------------------------------------------------------- overig
def heat_waves() -> str:
    paths = "".join(
        f'<path d="M{x} 150 C {x-14} 120, {x+14} 100, {x} 72 S {x-14} 24, {x} 6" '
        f'stroke="{b.HEAT}" stroke-width="5" fill="none" stroke-linecap="round" stroke-opacity="{o}"/>'
        for x, o in [(50, 0.6), (100, 1), (150, 0.6)]
    )
    return _svg(200, 156, paths)


def snowflake() -> str:
    arms = "".join(
        f'<g transform="rotate({a} 30 30)"><path d="M30 4 V56 M30 14 l-7 -7 M30 14 l7 -7 '
        f'M30 46 l-7 7 M30 46 l7 7" stroke="{b.COLD}" stroke-width="3" '
        f'stroke-linecap="round" fill="none"/></g>'
        for a in (0, 60, 120)
    )
    return _svg(60, 60, arms)


def thermometer(level: float, color: str) -> str:
    """Thermometer; level 0..1 bepaalt de vulling."""
    top, bottom = 14, 196
    y = bottom - (bottom - top) * max(0.0, min(level, 1.0))
    body = f"""
      <rect x="24" y="6" width="32" height="200" rx="16" fill="{b.PAPER}" stroke="{b.INK}" stroke-width="3"/>
      <rect x="32" y="{y:.0f}" width="16" height="{bottom - y + 8:.0f}" rx="8" fill="{color}"/>
      <circle cx="40" cy="222" r="30" fill="{color}" stroke="{b.INK}" stroke-width="3"/>
      <rect x="32" y="190" width="16" height="20" fill="{color}"/>
    """
    return _svg(80, 256, body)


# ---------------------------------------------------------------- helpers
def _mix(c1: str, c2: str, t: float) -> str:
    a = [int(c1[i : i + 2], 16) for i in (1, 3, 5)]
    z = [int(c2[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, z))


ALL = {
    "laptop_cold": lambda: laptop(0.0),
    "laptop_warm": lambda: laptop(1.0),
    "cat_cold": cat_cold,
    "cat_sleeping": cat_sleeping,
    "heat_waves": heat_waves,
    "snowflake": snowflake,
    "thermo_cold": lambda: thermometer(0.18, b.COLD),
    "thermo_warm": lambda: thermometer(0.82, b.HEAT),
}


def write_all(scale: float = 4.0) -> dict[str, Path]:
    import cairosvg

    ASSETS.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, fn in ALL.items():
        svg = fn()
        (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")
        png = ASSETS / f"{name}.png"
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(png), scale=scale)
        out[name] = png
    return out


if __name__ == "__main__":
    for k, v in write_all().items():
        print(f"{k:14s} -> {v.relative_to(ROOT)}")
