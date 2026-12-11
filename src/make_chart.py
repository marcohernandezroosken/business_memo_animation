"""Grafiek: oppervlaktetemperatuur van de dichte laptop na het aanzetten van CPU OverHeat.

LET OP: de data zijn gesimuleerd (een eenvoudige opwarmcurve). De grafiek
zegt dat ook zelf, zodat hij niet als meting kan worden aangezien.
Vervang `simulate()` door echte meetwaarden als die er zijn.
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

import brand as b

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "assets" / "chart_warmup.png"

T_START, T_MAX, ON_AT, TAU = 21.0, 36.5, 5.0, 8.0  # °C, °C, minuut, tijdconstante
COMFORT = (30.0, 38.0)  # comfortzone kat (ruwe aanname, illustratief)


def simulate(minutes: int = 60):
    xs = [m / 2 for m in range(minutes * 2 + 1)]
    ys = [
        T_START if x < ON_AT else T_START + (T_MAX - T_START) * (1 - math.exp(-(x - ON_AT) / TAU))
        for x in xs
    ]
    return xs, ys


def main() -> Path:
    if any(b.FONT in f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = b.FONT
    xs, ys = simulate()
    enter = next(x for x, y in zip(xs, ys) if y >= COMFORT[0])

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    fig.patch.set_facecolor(b.PAPER)
    ax.set_facecolor(b.PAPER)
    ax.axhspan(*COMFORT, color=b.MIST, zorder=0)
    ax.text(59.5, COMFORT[0] + 0.4, "comfortzone kat (30–38 °C)", ha="right", va="bottom", color=b.MUTED, fontsize=12)
    ax.plot(xs, ys, color=b.HEAT, lw=2.5, solid_capstyle="round", zorder=3)
    ax.axvline(ON_AT, color=b.MUTED, lw=1, ls=(0, (3, 3)))
    ax.text(ON_AT + 0.6, 39.6, "CPU OverHeat aan", color=b.INK, fontsize=12, va="top")
    ax.scatter([enter], [COMFORT[0]], s=60, color=b.HEAT, edgecolor=b.PAPER, linewidth=2, zorder=4)
    ax.annotate(
        f"kat neemt plaats\nna {enter - ON_AT:.0f} minuten",
        xy=(enter, COMFORT[0]), xytext=(enter + 8, 25.5),
        fontsize=12, color=b.INK,
        arrowprops=dict(arrowstyle="-", color=b.MUTED, lw=1),
    )
    ax.text(60, ys[-1] + 0.4, f"{ys[-1]:.0f} °C", ha="right", va="bottom", fontsize=13, color=b.INK, weight="bold")

    ax.set_xlim(0, 60)
    ax.set_ylim(18, 40)
    ax.set_yticks([20, 25, 30, 35, 40])
    ax.set_xlabel("minuten", color=b.MUTED, fontsize=12)
    ax.set_ylabel("deksel, °C", color=b.MUTED, fontsize=12)
    ax.grid(axis="y", color=b.MIST, lw=1)
    ax.tick_params(colors=b.MUTED, labelsize=11, length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(b.MUTED)
    fig.text(0.01, 0.01, "Gesimuleerde data, ter illustratie.", color=b.MUTED, fontsize=10)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=b.PAPER)
    plt.close(fig)
    return OUT


if __name__ == "__main__":
    print(main().relative_to(ROOT))
