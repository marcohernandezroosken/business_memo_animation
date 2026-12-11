# Projectinstructies voor GitHub Copilot

Dit project maakt presentaties met code: een SCQA-deck (.pptx), een korte
uitlegvideo (Manim) en beeldmateriaal in de huisstijl. De voorbeeldcasus
"CPU OverHeat" (kat op warme laptop) is fictief en dient als sjabloon.

## Werkwijze
- Antwoord in het Nederlands, formeel (u-vorm), zakelijk en zonder complimenten.
- Alle commando's lopen via `python run.py ...` (werkt ook op Windows). Zie `README.md`.
- Kleuren en lettertype staan uitsluitend in `src/brand.py`. Gebruik nooit losse hexcodes
  in andere bestanden; voeg zo nodig een naam toe in `brand.py`.
- Welke assets er zijn en waar ze vandaan komen staat in `assets.toml`.
  Vervang beelden via dit bestand, niet door code aan te passen.
- Deze Copilot-omgeving heeft geen beeldgeneratie. Nieuwe beelden komen uit:
  1. stockfoto's of eigen foto's in `assets_src/`, gestileerd met `src/stylize.py`;
  2. Microsoft Fluent Emoji 3D (MIT) via `src/fluent.py` (standaard, `ASSET_STYLE = "fluent"`),
     of Phosphor-iconen (MIT) via `src/icons.py` bij `ASSET_STYLE = "silhouet"`;
  3. beelden die de gebruiker zelf in Microsoft 365 Copilot maakt met de prompts uit
     `docs/m365-copilot-beeldprompts.md`, daarna gestileerd met `src/stylize.py`.
- Controleer na elke wijziging het resultaat: `python run.py deck` en open
  `build/cpu_overheat.pptx`, of bekijk de PNG's in `build/assets/` en `build/stijlbord.png`.

## Vertrouwelijkheid
- Zet geen klant-, personeels- of financiële gegevens in beelden of in `assets_src/`
  als die map naar een gedeelde repository gaat. `build/` staat in `.gitignore`.
- Noem bronnen en licenties van toegevoegde foto's in `assets_src/BRONNEN.md`.

## Valkuilen
- Manim: gebruik `Text`, niet `Tex`/`MathTex` (LaTeX is meestal niet geïnstalleerd).
- python-pptx kent geen Morph; `morph()` in `src/build_deck.py` voegt de XML zelf toe.
  Objecten die moeten 'meebewegen' krijgen op elke slide dezelfde naam met `!!`-voorvoegsel.
- rembg downloadt bij eerste gebruik een model van GitHub. Is dat geblokkeerd, gebruik dan
  `background = "plain"` (egale achtergrond) of `"grabcut"`, of zet het `.onnx`-bestand
  handmatig neer en wijs `REMBG_HOME` ernaar.
