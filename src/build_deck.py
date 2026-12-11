"""Bouwt het SCQA-deck 'CPU OverHeat' als .pptx met python-pptx.

- Alle beelden komen uit build/assets (eigen SVG-illustraties + matplotlib).
- Illustraties met dezelfde naam (bijv. '!!kat') op opeenvolgende slides
  worden in PowerPoint door de Morph-overgang vloeiend verplaatst en geschaald.
- Als de Manim-video bestaat, wordt die op de animatieslide ingevoegd.

Gebruik:  python src/build_deck.py   ->  build/cpu_overheat.pptx
"""
from __future__ import annotations

from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

import brand as b
import build_assets

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
A = BUILD / "assets"
VIDEO_DIRS = ["1080p60", "720p30", "480p15"]


def rgb(hex_: str) -> RGBColor:
    return RGBColor.from_string(hex_.lstrip("#"))


# ------------------------------------------------------------------ helpers
def text(slide, x, y, w, h, s, size=20, color=b.INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, name=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    for i, line in enumerate(s.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = b.FONT
        r.font.color.rgb = rgb(color)
    return box


def picture(slide, name, img, x, y, w=None, h=None):
    pic = slide.shapes.add_picture(str(A / f"{img}.png"), Inches(x), Inches(y),
                                   Inches(w) if w else None, Inches(h) if h else None)
    pic.name = name  # '!!' prefix: Morph koppelt objecten op naam
    return pic


def rect(slide, x, y, w, h, fill, name=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    return s


def kicker(slide, letter, word, color):
    """Klein SCQA-label linksboven: 'S  Situatie'."""
    rect(slide, 0.6, 0.55, 0.5, 0.5, color, name="!!scqa", shape=MSO_SHAPE.OVAL)
    text(slide, 0.6, 0.55, 0.5, 0.5, letter, 18, b.PAPER, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(slide, 1.25, 0.58, 4, 0.5, word, 16, b.MUTED)


def desk(slide):
    rect(slide, 0, 6.35, 13.333, 1.15, b.DESK, name="!!bureau")
    rect(slide, 0, 6.3, 13.333, 0.06, b.DESK_EDGE, name="!!bureaurand")


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def morph(slide):
    """Voegt een Morph-overgang toe (PowerPoint 2019/365); oudere versies tonen een fade."""
    xml = (
        '<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
        '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
        '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow">'
        '<p159:morph option="byObject"/></p:transition></mc:Choice>'
        '<mc:Fallback><p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow">'
        "<p:fade/></p:transition></mc:Fallback></mc:AlternateContent>"
    )
    el = etree.fromstring(xml)
    sld = slide._element
    timing = sld.find("{http://schemas.openxmlformats.org/presentationml/2006/main}timing")
    if timing is not None:
        timing.addprevious(el)
    else:
        sld.append(el)


# ------------------------------------------------------------------ scène
DESK_Y = 6.33  # bovenkant bureaublad (inch)
ICONS = {  # sleutel -> (Phosphor, Fluent)
    "power": ("power", "fl_electric-plug"), "cpu": ("cpu", "fl_gear"),
    "heat": ("thermometer-hot", "fl_fire"), "cat": ("cat", "fl_zzz"),
    "energy": ("lightning", "fl_high-voltage"), "hardware": ("wrench", "fl_wrench"),
    "policy": ("scales", "fl_balance-scale"),
}


def icon(slide, key, x, y, size):
    ph, fl = ICONS[key]
    name = fl if b.ASSET_STYLE == "fluent" else ph
    return slide.shapes.add_picture(str(A / "icons" / f"{name}.png"), Inches(x), Inches(y), Inches(size))


def laptop_on_desk(slide, img, x=7.6, w=4.8):
    pic = picture(slide, "!!laptop", img, x, 0, w=w)
    pic.top = Inches(DESK_Y + 0.08) - pic.height
    return pic


def cat_on_desk(slide, img, x, h):
    pic = picture(slide, "!!kat", img, x, 0, h=h)
    pic.top = Inches(DESK_Y + 0.05) - pic.height
    return pic


def cat_on_laptop(slide, img, lap, w=2.9):
    pic = picture(slide, "!!kat", img, 0, 0, w=w)
    pic.left = lap.left + (lap.width - pic.width) // 2
    pic.top = lap.top + int(lap.height * 0.42) - pic.height
    return pic


def heat_above(slide, lap):
    pic = picture(slide, "!!warmte", "heat_waves", 0, 0, h=1.1)
    pic.left = lap.left - Inches(0.75)
    pic.top = lap.top - Inches(0.75)
    return pic


def thermometer(slide, img, y):
    from PIL import Image

    w, h = Image.open(A / f"{img}.png").size
    pic = picture(slide, "!!thermo", img, 0, y, h=2.6 if w / h < 0.6 else 1.8)
    pic.left = Inches(13.333 - 0.6) - pic.width
    return pic


def scene(slide, key: str) -> bool:
    """Plaatst de AI-scène build/assets/<key>.png op de rechterhelft (aflopend tot de rand).
    Geeft False als die scène er (nog) niet is; de slide valt dan terug op de losse objecten."""
    src = A / f"{key}.png"
    if not src.exists():
        return False
    from PIL import Image

    iw, ih = Image.open(src).size
    x, w, h = 5.75, 13.333 - 5.75, 7.5
    pic = slide.shapes.add_picture(str(src), Inches(x), 0, Inches(w), Inches(h))
    pic.name = "!!scene"
    target, actual = w / h, iw / ih
    if actual > target:
        c = (1 - target / actual) / 2
        pic.crop_left = pic.crop_right = c
    else:
        c = (1 - actual / target) / 2
        pic.crop_top = pic.crop_bottom = c
    return True


def find_video():
    for d in VIDEO_DIRS:
        p = BUILD / "media" / "videos" / "cpu_overheat" / d / "CpuOverheat.mp4"
        if p.exists():
            return p
    return None


def poster(video: Path) -> Path:
    """Laatste frame van de video als voorbeeldbeeld (via PyAV, zit al bij Manim)."""
    import av

    out = A / "video_poster.png"
    with av.open(str(video)) as c:
        frame = None
        for frame in c.decode(video=0):
            pass
        frame.to_image().save(out)
    return out


# ------------------------------------------------------------------ slides
def build() -> Path:
    build_assets.build()

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    new = lambda: prs.slides.add_slide(blank)

    # 1 — titel
    s = new()
    if scene(s, "scene_titel"):
        text(s, 0.8, 1.2, 4.8, 2.4, "CPU OverHeat", 60, b.INK, True)
        text(s, 0.8, 3.0, 4.6, 1.6, "Hoe een dichtgeklapte werklaptop\neen verwarmd kattenbed werd", 24, b.MUTED)
        text(s, 0.8, 6.65, 4.8, 0.4, "Interne presentatie · humoristische casus", 14, b.INK)
    else:
        desk(s)
        text(s, 0.8, 1.2, 7, 1.4, "CPU OverHeat", 66, b.INK, True)
        text(s, 0.8, 2.55, 6.4, 1.4, "Hoe een dichtgeklapte werklaptop\neen verwarmd kattenbed werd", 26, b.MUTED)
        text(s, 0.8, 6.65, 8, 0.4, "Interne presentatie · humoristische casus", 14, b.INK)
        lap = laptop_on_desk(s, "laptop_warm")
        heat_above(s, lap)
        cat_on_laptop(s, "cat_sleeping", lap)
    notes(s, "Openingsbeeld: het eindresultaat meteen laten zien. De rest van het verhaal legt uit hoe we hier kwamen.")

    # 2 — situatie
    s = new()
    sc = scene(s, "scene_situatie")
    if not sc:
        desk(s)
    kicker(s, "S", "Situatie", b.COLD)
    tw = 4.8 if sc else 7.2
    text(s, 0.6, 1.3, tw, 2.2, "Collega's werken thuis. Na werktijd gaat de laptop dicht.", 34 if sc else 36, b.INK, True)
    text(s, 0.6, 3.6 if sc else 3.15, tw - 0.4, 2, "Het bureau blijft achter als koud, leeg vlak.\nDe laptop staat idle en verbruikt bijna niets.", 20, b.MUTED)
    if not sc:
        laptop_on_desk(s, "laptop_cold")
        cat_on_desk(s, "cat_cold", 5.4, 2.2)
        thermometer(s, "thermo_cold", 1.2)
    morph(s)
    notes(s, "Herkenbare situatie, geen oordeel. Kort houden.")

    # 3 — complicatie
    s = new()
    sc = scene(s, "scene_complicatie")
    if not sc:
        desk(s)
    kicker(s, "C", "Complicatie", b.COLD)
    tw = 4.8 if sc else 7.2
    text(s, 0.6, 1.3, tw, 2.2, "De kat zoekt warmte, maar het bureau is koud.", 34 if sc else 36, b.INK, True)
    text(s, 0.6, 3.6 if sc else 3.15, tw - 0.4, 2, "Een kat zoekt een plek rond 30 tot 38 °C.\nDe dichte laptop haalt dat niet.", 20, b.MUTED)
    if not sc:
        laptop_on_desk(s, "laptop_cold")
        cat_on_desk(s, "cat_cold", 5.9, 2.4)
        thermometer(s, "thermo_cold", 1.2)
        for i, (x, y) in enumerate([(7.4, 1.3), (8.6, 2.1), (9.9, 1.0), (11.0, 2.4)]):
            picture(s, f"!!sneeuw{i}", "snowflake", x, y, w=0.45)
    morph(s)
    notes(s, "Hier zit de spanning: koud bureau, koude kat. De sneeuwvlokken mogen een glimlach opleveren.")

    # 4 — vraag
    s = new()
    rect(s, 0, 0, 13.333, 7.5, b.INK, name="!!vlak")
    text(s, 0.9, 0.7, 4, 0.5, "Vraag", 16, "#9aa1ad")
    text(s, 0.9, 1.6, 11.2, 3.6, "Hoe maken we van een idle laptop een warme slaapplek?", 54, b.PAPER, True,
         anchor=MSO_ANCHOR.MIDDLE)
    thermometer(s, "thermo_cold", 4.4)
    morph(s)
    notes(s, "Laat de vraag even staan. Pauze.")

    # 5 — antwoord
    s = new()
    sc = scene(s, "scene_antwoord")
    if not sc:
        desk(s)
    kicker(s, "A", "Antwoord", b.HEAT)
    steps = ["Knop aan", "CPU draait\ngecontroleerd", "Deksel wordt\n± 36 °C", "Kat slaapt"]
    if sc:  # scène rechts: titel en stappen verticaal links
        text(s, 0.6, 1.3, 4.9, 1.6, "CPU OverHeat zet een idle laptop om in een warme plek.", 28, b.INK, True)
        for i, (st, ic) in enumerate(zip(steps, ["power", "cpu", "heat", "cat"])):
            y = 3.15 + i * 0.95
            last = i == len(steps) - 1
            box = rect(s, 0.6, y, 4.6, 0.78, b.HEAT if last else b.MIST, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            box.adjustments[0] = 0.2
            icon(s, ic, 0.78, y + 0.14, 0.5)
            text(s, 1.5, y, 3.6, 0.78, st.replace("\n", " "), 16, b.PAPER if last else b.INK, True,
                 anchor=MSO_ANCHOR.MIDDLE)
    else:
        text(s, 0.6, 1.3, 9, 1.0, "CPU OverHeat zet een idle laptop om in een warme plek.", 34, b.INK, True)
        for i, (st, ic) in enumerate(zip(steps, ["power", "cpu", "heat", "cat"])):
            x = 0.6 + i * 2.05
            icon(s, ic, x + 0.6, 2.55, 0.55)
            fill = b.HEAT if i == len(steps) - 1 else b.MIST
            box = rect(s, x, 3.2, 1.75, 1.05, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            box.adjustments[0] = 0.18
            text(s, x, 3.2, 1.75, 1.05, st, 15, b.PAPER if i == len(steps) - 1 else b.INK, True,
                 PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
            if i:
                c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x - 0.28), Inches(3.725),
                                           Inches(x - 0.04), Inches(3.725))
                c.line.color.rgb = rgb(b.MUTED)
                c.line.width = Pt(2)
        lap = laptop_on_desk(s, "laptop_warm")
        heat_above(s, lap)
        cat_on_laptop(s, "cat_sleeping", lap)
        thermometer(s, "thermo_warm", 1.2)
    morph(s)
    notes(s, "Het antwoord als eenvoudige keten. In de demo: de kat verhuist via Morph van het bureau naar de laptop.")

    # 6 — resultaat
    s = new()
    kicker(s, "A", "Resultaat", b.HEAT)
    text(s, 0.6, 1.25, 12, 0.9, "Binnen zeven minuten ligt de deksel in de comfortzone", 32, b.INK, True)
    s.shapes.add_picture(str(A / "chart_warmup.png"), Inches(1.2), Inches(2.15), height=Inches(5.0))
    notes(s, "Gesimuleerde curve. Met echte metingen (bijv. een goedkope IR-thermometer) wordt dit sterker.")

    # 7 — animatie
    s = new()
    kicker(s, "A", "In beeld", b.HEAT)
    text(s, 0.6, 1.25, 12, 0.9, "De casus in 25 seconden", 32, b.INK, True)
    video = find_video()
    if video:
        s.shapes.add_movie(str(video), Inches(1.9), Inches(2.2), Inches(9.5), Inches(5.34),
                           poster_frame_image=str(poster(video)), mime_type="video/mp4")
    else:
        text(s, 1.9, 3.5, 9.5, 1, "Video nog niet gerenderd: draai `make video` en daarna `make deck`.", 20, b.MUTED)
    notes(s, "Video gemaakt met Manim (open source, de bibliotheek achter 3Blue1Brown).")

    # 8 — kanttekeningen
    s = new()
    kicker(s, "A", "Kanttekeningen en volgende stap", b.INK)
    text(s, 0.6, 1.25, 12, 0.9, "Leuk als verhaal, maar we tekenen het niet als beleid", 32, b.INK, True)
    cols = [
        ("Energie", "Een laptop die bewust warm draait, verbruikt stroom zonder werk te doen. Een kattenmand met warmtepad is zuiniger."),
        ("Hardware", "Langdurig hoge temperaturen verkorten de levensduur van accu en onderdelen. Een dichte laptop koelt slechter."),
        ("Beleid", "Bedrijfslaptops zijn voor werk. Dit voorbeeld dient om een verhaal te vertellen, niet als advies."),
    ]
    for i, ((h, body), ic) in enumerate(zip(cols, ["energy", "hardware", "policy"])):
        x = 0.6 + i * 4.1
        rect(s, x, 2.4, 3.8, 3.6, b.MIST)
        icon(s, ic, x + 0.3, 2.6, 0.6)
        text(s, x + 0.3, 3.3, 3.2, 0.6, h, 22, b.INK, True)
        text(s, x + 0.3, 3.9, 3.2, 2.0, body, 16, b.INK)
    text(s, 0.6, 6.5, 12, 0.5, "Volgende stap: dezelfde aanpak (SCQA, eigen illustraties, Morph, Manim) toepassen op een echte casus.",
         16, b.MUTED)
    notes(s, "Sluit serieus af: de vorm is herbruikbaar, de tool zelf is een grap.")

    out = BUILD / "cpu_overheat.pptx"
    prs.save(out)
    return out


if __name__ == "__main__":
    print(build().relative_to(ROOT))
