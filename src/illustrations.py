"""Eenvoudige vectorillustraties, met de hand in SVG geschreven.

Alles hier is eigen werk (geen externe assets), dus vrij te gebruiken.
Elke functie geeft een SVG-string terug; `write_all()` schrijft ze als
.svg én .png naar build/assets. De deck-bouwer en de Manim-animatie
gebruiken exact dezelfde bestanden, zodat alles één beeldtaal heeft.
"""
from __future__ import annotations

import math
from pathlib import Path

import brand as b

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "build" / "assets"


def _svg(w: int, h: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">{body}</svg>'
    )


# ---------------------------------------------------------------- laptop
def laptop(warm: float = 0.0) -> str:
    """Dichtgeklapte laptop, licht van bovenaf gezien.

    warm: 0 = koud/idle, 1 = CPU OverHeat op vol vermogen.
    """
    glow = ""
    if warm > 0:
        glow = (
            f'<ellipse cx="180" cy="66" rx="{105 * warm:.0f}" ry="{18 * warm:.0f}" '
            f'fill="#ffd2a8" fill-opacity="{0.55 * warm:.2f}"/>'
        )
    lid = _mix(b.LID, b.HEAT, 0.55 * warm)
    edge = _mix(b.LID_EDGE, "#b8401a", 0.55 * warm)
    body = f"""
      <ellipse cx="180" cy="112" rx="175" ry="8" fill="{b.INK}" fill-opacity=".18"/>
      <path d="M10 90 L350 90 L350 100 Q350 106 344 106 L16 106 Q10 106 10 100 Z" fill="{edge}"/>
      <path d="M34 38 L326 38 Q332 38 334 44 L350 90 L10 90 L26 44 Q28 38 34 38 Z" fill="{lid}"/>
      <path d="M34 38 L326 38 Q332 38 334 44 L336 48 L24 48 L26 44 Q28 38 34 38 Z"
            fill="#ffffff" fill-opacity=".28"/>
      {glow}
      <circle cx="180" cy="66" r="7" fill="#ffffff" fill-opacity=".55"/>
      <rect x="160" y="92" width="40" height="4" rx="2" fill="{b.INK}" fill-opacity=".25"/>
    """
    return _svg(360, 120, body)


# ---------------------------------------------------------------- katten
def cat_cold() -> str:
    """Zittende kat die het koud heeft: ineengedoken, rillend."""
    shiver = "".join(
        f'<path d="M{x} {y} q{d*8} 6 0 12 q{-d*8} 6 0 12" stroke="{b.COLD}" '
        f'stroke-width="4" fill="none" stroke-linecap="round"/>'
        for x, y, d in [(18, 120, 1), (8, 160, 1), (182, 120, -1), (192, 160, -1)]
    )
    body = f"""
      <ellipse cx="100" cy="252" rx="78" ry="8" fill="{b.INK}" fill-opacity=".18"/>
      <path d="M150 238 C 190 236, 196 200, 172 188" stroke="{b.CAT}" stroke-width="16"
            fill="none" stroke-linecap="round"/>
      <ellipse cx="100" cy="180" rx="62" ry="72" fill="{b.CAT}"/>
      <path d="M58 150 Q100 132 142 150" stroke="{b.CAT_DARK}" stroke-width="7" fill="none" stroke-linecap="round"/>
      <path d="M50 180 Q100 160 150 180" stroke="{b.CAT_DARK}" stroke-width="7" fill="none" stroke-linecap="round"/>
      <ellipse cx="100" cy="205" rx="30" ry="40" fill="{b.CAT_LIGHT}"/>
      <ellipse cx="78" cy="246" rx="16" ry="9" fill="{b.CAT_LIGHT}"/>
      <ellipse cx="122" cy="246" rx="16" ry="9" fill="{b.CAT_LIGHT}"/>
      <polygon points="62,72 66,22 98,56" fill="{b.CAT}"/>
      <polygon points="138,72 134,22 102,56" fill="{b.CAT}"/>
      <polygon points="70,64 72,38 88,56" fill="{b.CAT_EAR}"/>
      <polygon points="130,64 128,38 112,56" fill="{b.CAT_EAR}"/>
      <circle cx="100" cy="90" r="46" fill="{b.CAT}"/>
      <path d="M66 70 Q100 58 134 70" stroke="{b.CAT_DARK}" stroke-width="6" fill="none" stroke-linecap="round"/>
      <circle cx="82" cy="92" r="6" fill="{b.INK}"/>
      <circle cx="118" cy="92" r="6" fill="{b.INK}"/>
      <circle cx="84" cy="90" r="2" fill="#fff"/>
      <circle cx="120" cy="90" r="2" fill="#fff"/>
      <path d="M72 84 L90 77" stroke="{b.INK}" stroke-width="3" stroke-linecap="round"/>
      <path d="M128 84 L110 77" stroke="{b.INK}" stroke-width="3" stroke-linecap="round"/>
      <polygon points="94,104 106,104 100,111" fill="{b.CAT_EAR}"/>
      <path d="M92 120 q8 -5 16 0" stroke="{b.INK}" stroke-width="3" fill="none" stroke-linecap="round"/>
      {shiver}
    """
    return _svg(200, 262, body)


def cat_sleeping() -> str:
    """Opgekrulde, slapende kat (past precies op de laptop)."""
    body = f"""
      <path d="M52 118 C 18 150, 110 172, 214 146" stroke="{b.CAT}" stroke-width="20"
            fill="none" stroke-linecap="round"/>
      <ellipse cx="140" cy="100" rx="110" ry="54" fill="{b.CAT}"/>
      <path d="M70 70 Q90 56 108 66" stroke="{b.CAT_DARK}" stroke-width="8" fill="none" stroke-linecap="round"/>
      <path d="M104 56 Q126 46 146 56" stroke="{b.CAT_DARK}" stroke-width="8" fill="none" stroke-linecap="round"/>
      <path d="M140 52 Q160 46 178 56" stroke="{b.CAT_DARK}" stroke-width="8" fill="none" stroke-linecap="round"/>
      <path d="M58 64 Q140 38 214 70" stroke="{b.CAT_LIGHT}" stroke-width="4" fill="none"
            stroke-linecap="round" stroke-opacity=".7"/>
      <polygon points="208,82 214,40 240,70" fill="{b.CAT}"/>
      <polygon points="244,70 268,40 272,86" fill="{b.CAT}"/>
      <polygon points="214,72 217,52 230,68" fill="{b.CAT_EAR}"/>
      <polygon points="252,70 264,54 266,78" fill="{b.CAT_EAR}"/>
      <circle cx="240" cy="104" r="42" fill="{b.CAT}"/>
      <ellipse cx="226" cy="140" rx="24" ry="11" fill="{b.CAT_LIGHT}"/>
      <path d="M216 102 q9 7 18 0" stroke="{b.INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>
      <path d="M246 102 q9 7 18 0" stroke="{b.INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>
      <polygon points="234,114 246,114 240,121" fill="{b.CAT_EAR}"/>
    """
    return _svg(290, 170, body)


# ---------------------------------------------------------------- overig
def heat_waves() -> str:
    paths = "".join(
        f'<path d="M{x} 150 C {x-18} 120, {x+18} 100, {x} 70 S {x-18} 20, {x} 4" '
        f'stroke="{b.HEAT}" stroke-width="7" fill="none" stroke-linecap="round" stroke-opacity="{o}"/>'
        for x, o in [(40, 0.55), (100, 0.85), (160, 0.55)]
    )
    return _svg(200, 156, paths)


def snowflake() -> str:
    arms = "".join(
        f'<g transform="rotate({a} 30 30)"><path d="M30 4 V56 M30 14 l-7 -7 M30 14 l7 -7 '
        f'M30 46 l-7 7 M30 46 l7 7" stroke="{b.COLD}" stroke-width="3.5" '
        f'stroke-linecap="round" fill="none"/></g>'
        for a in (0, 60, 120)
    )
    return _svg(60, 60, arms)


def thermometer(level: float, color: str) -> str:
    """Thermometer; level 0..1 bepaalt de vulling."""
    top, bottom = 14, 196
    y = bottom - (bottom - top) * max(0.0, min(level, 1.0))
    body = f"""
      <rect x="24" y="6" width="32" height="200" rx="16" fill="{b.MIST}" stroke="{b.INK}" stroke-width="4"/>
      <rect x="32" y="{y:.0f}" width="16" height="{bottom - y + 8:.0f}" rx="8" fill="{color}"/>
      <circle cx="40" cy="222" r="30" fill="{color}" stroke="{b.INK}" stroke-width="4"/>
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
