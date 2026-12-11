"""CPU OverHeat — korte uitlegvideo in Manim (de bibliotheek achter 3Blue1Brown).

Renderen (vanuit de projectmap, na `make assets`):
    manim -qm animation/cpu_overheat.py CpuOverheat     # 720p, snel
    manim -qh animation/cpu_overheat.py CpuOverheat     # 1080p, voor de presentatie

De scène gebruikt dezelfde SVG-illustraties als het deck (build/assets),
zodat video en slides één beeldtaal delen.
"""
from __future__ import annotations

import sys
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, ORIGIN,
    Circle, Create, Group, ImageMobject, FadeIn, FadeOut, FadeTransform, Group, Indicate, LaggedStart,
    Rectangle, RoundedRectangle, Scene, SVGMobject, Text, ValueTracker, VGroup,
    Wiggle, always_redraw, config, interpolate_color, linear, ManimColor, smooth,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import brand as b  # noqa: E402

ASSETS = ROOT / "build" / "assets"
config.background_color = b.PAPER

T_COLD, T_WARM = 19, 36


def svg(name: str, width=None, height=None):
    """Vector-asset als SVG; is die vervangen door een gestileerde foto, dan de PNG."""
    path = ASSETS / f"{name}.svg"
    if path.exists():
        return SVGMobject(str(path), width=width, height=height)
    png = ASSETS / f"{name}.png"
    if not png.exists():
        raise SystemExit("Eerst de assets maken: python run.py assets")
    m = ImageMobject(str(png))
    if width:
        m.width = width
    if height:
        m.height = height
    return m


def label(text: str, size: int = 30, color: str = b.INK, weight: str = "NORMAL") -> Text:
    return Text(text, font=b.FONT, font_size=size, color=color, weight=weight)


class CpuOverheat(Scene):
    def construct(self):
        temp = ValueTracker(T_COLD)
        heat = lambda: (temp.get_value() - T_COLD) / (T_WARM - T_COLD)  # 0..1

        # ------------------------------------------------ decor
        desk = Rectangle(width=16, height=2.2, fill_color=b.DESK, fill_opacity=1, stroke_width=0)
        desk.to_edge(DOWN, buff=0)
        desk_edge = Rectangle(width=16, height=0.12, fill_color=b.DESK_EDGE, fill_opacity=1, stroke_width=0)
        desk_edge.next_to(desk, UP, buff=0)
        desk_top = desk_edge.get_top()[1]

        laptop = svg("laptop_cold", width=5.2).move_to([0.6, 0, 0])
        laptop.align_to([0, desk_top - 0.08, 0], DOWN)
        laptop_warm = svg("laptop_warm", width=5.2).move_to(laptop)

        clock = label("Thuiswerkdag, 17:31", 26, b.MUTED).to_corner(UP + LEFT)
        caption = label("De laptop is dicht. Het bureau is koud.", 34).to_edge(UP, buff=1.1)

        # ------------------------------------------------ thermometer
        tube = RoundedRectangle(corner_radius=0.22, width=0.46, height=3.2,
                                stroke_color=b.INK, stroke_width=4, fill_color=b.MIST, fill_opacity=1)
        bulb = Circle(radius=0.38, stroke_color=b.INK, stroke_width=4, fill_opacity=1)
        thermo = VGroup(tube, bulb).move_to([5.6, 0.9, 0])
        bulb.next_to(tube, DOWN, buff=-0.18)

        def col():
            return interpolate_color(ManimColor(b.COLD), ManimColor(b.HEAT), heat())

        bulb.add_updater(lambda m: m.set_fill(col()))
        fill = always_redraw(lambda: Rectangle(
            width=0.22, height=0.35 + 2.5 * (0.15 + 0.85 * heat()),
            fill_color=col(), fill_opacity=1, stroke_width=0,
        ).align_to(bulb.get_center(), DOWN).set_x(tube.get_x()))
        reading = always_redraw(lambda: label(f"{temp.get_value():.0f} °C", 34, b.INK, "BOLD")
                                .next_to(tube, LEFT, buff=0.35))

        # ------------------------------------------------ 1. situatie
        self.add(desk, desk_edge)
        self.play(FadeIn(laptop, shift=UP * 0.2), FadeIn(clock), run_time=1)
        self.play(FadeIn(thermo), FadeIn(fill), FadeIn(reading), FadeIn(caption))

        cat = svg("cat_cold", height=2.6)
        cat.move_to([-4.6, 0, 0]).align_to([0, desk_top - 0.05, 0], DOWN)
        self.play(FadeIn(cat, shift=RIGHT * 1.5), run_time=1.2)

        flakes = Group(*[svg("snowflake", width=0.42).move_to([x, 4.4, 0])
                          for x in (-5.8, -4.4, -3.2, -2.0)])
        self.play(
            LaggedStart(*[f.animate(rate_func=linear).shift(DOWN * 3.8).set_opacity(0) for f in flakes],
                        lag_ratio=0.25),
            Wiggle(cat, scale_value=1.02, rotation_angle=0.03, n_wiggles=8),
            run_time=2.5,
        )
        self.remove(flakes)
        self.play(FadeTransform(caption, caption2 := label("De kat heeft het koud.", 34).move_to(caption)))
        self.wait(0.6)

        # ------------------------------------------------ 2. de knop
        button = RoundedRectangle(corner_radius=0.25, width=4.2, height=0.8,
                                  fill_color=b.INK, fill_opacity=1, stroke_width=0)
        btxt = label("CPU OverHeat: UIT", 26, b.PAPER, "BOLD").move_to(button)
        btn = VGroup(button, btxt).next_to(laptop, UP, buff=1.0)
        self.play(FadeIn(btn, shift=DOWN * 0.2),
                  FadeTransform(caption2, caption3 := label("Gelukkig is er een tool.", 34).move_to(caption)))
        btn_on = VGroup(button.copy().set_fill(b.HEAT), label("CPU OverHeat: AAN", 26, b.PAPER, "BOLD").move_to(button))
        self.play(Indicate(btn, scale_factor=0.92, color=b.HEAT), run_time=0.6)
        self.play(FadeTransform(btn, btn_on), run_time=0.4)

        # ------------------------------------------------ 3. opwarmen
        waves = svg("heat_waves", height=1.1).next_to(laptop, UP, buff=0.05)
        self.play(
            temp.animate.set_value(T_WARM),
            FadeIn(laptop_warm),
            FadeTransform(caption3, caption4 := label("De dichte laptop wordt lekker warm.", 34).move_to(caption)),
            run_time=3.5, rate_func=smooth,
        )
        self.remove(laptop)
        for _ in range(2):
            w = waves.copy().set_opacity(0)
            self.play(w.animate.set_opacity(1).shift(UP * 0.25), run_time=0.5)
            self.play(w.animate.set_opacity(0).shift(UP * 0.35), run_time=0.6)
            self.remove(w)

        # ------------------------------------------------ 4. de kat neemt plaats
        self.play(FadeOut(btn_on, shift=UP * 0.2))
        sleeping = svg("cat_sleeping", width=3.2)
        sleeping.move_to(laptop_warm.get_center())
        sleeping.align_to(laptop_warm.get_top() + DOWN * laptop_warm.height * 0.42, DOWN)
        self.play(cat.animate.move_to(sleeping.get_center() + LEFT * 0.6 + UP * 0.4).scale(0.85),
                  run_time=1.2, path_arc=-0.9)
        self.play(FadeTransform(cat, sleeping), run_time=0.8)
        self.play(FadeTransform(caption4, caption5 := label("Missie geslaagd.", 34).move_to(caption)))

        zs = VGroup(*[label("z", s, b.MUTED, "BOLD") for s in (28, 36, 46)])
        for i, z in enumerate(zs):
            z.move_to(sleeping.get_top() + LEFT * (0.2 + 0.35 * i) + UP * (0.3 + 0.45 * i))
        self.play(LaggedStart(*[FadeIn(z, shift=UP * 0.3) for z in zs], lag_ratio=0.4), run_time=1.6)
        self.wait(1.2)

        # ------------------------------------------------ 5. afsluiter
        end = VGroup(
            label("CPU OverHeat", 64, b.INK, "BOLD"),
            label("Restwarmte met een doel.", 34, b.MUTED),
        ).arrange(DOWN, buff=0.3).move_to(ORIGIN + UP * 2.5)
        self.play(FadeOut(caption5), FadeOut(clock), FadeOut(zs), FadeIn(end, shift=UP * 0.2))
        self.wait(2)
