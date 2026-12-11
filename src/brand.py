"""Huisstijl op één plek.

Vervang deze waarden door de eigen huiskleuren en het eigen lettertype;
alle scripts (illustraties, grafiek, animatie, deck) lezen alleen dit bestand.
"""

# Kleuren (hex). Rolverdeling: één dominante kleur, één steunkleur, één accent.
INK = "#16181d"      # tekst en lijnen
PAPER = "#ffffff"    # achtergrond
MIST = "#eef1f5"     # rustige vlakken
MUTED = "#6b7280"    # bijschriften
COLD = "#2f6fde"     # 'koud': situatie en complicatie
HEAT = "#ff5a1f"     # 'warm': het accent, de oplossing
DESK = "#d9c3a5"     # bureaublad
DESK_EDGE = "#b89d7b"

# Kat (grijze cyperse kat)
CAT = "#5b5f6e"
CAT_DARK = "#454856"
CAT_LIGHT = "#80859a"
CAT_EAR = "#f2a7b5"

# Laptop
LID = "#9aa1ad"
LID_EDGE = "#6d7380"
LID_LIGHT = "#c9ced6"

# Lettertype. Inter is open source (SIL OFL). Staat het niet op de laptop
# van de presentator, kies dan een systeemletter zoals "Segoe UI" of "Calibri".
FONT = "Inter"

# Kleuren voor assets (foto -> illustratie). Twee of drie per asset, bijv.
# ink + accent + tint. Pas aan zodra de bedrijfskleuren bekend zijn.
TINT = "#e6eaf0"      # lichte vulkleur
WARM_TINT = "#ffe3d6" # lichte tint bij het warme accent

# Beeldstijl van de illustraties:
#   "fluent"   : Microsoft Fluent Emoji 3D (MIT), zie src/fluent.py
#   "silhouet" : eigen vlakke silhouetten in de huiskleuren, zie src/illustrations.py
ASSET_STYLE = "fluent"
