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
- **Beelden maakt u niet zelf.** U schrijft prompts; de gebruiker genereert de beelden in
  Microsoft 365 Copilot. Werkwijze (skill `ai-beeldprompts`):
  1. `beeldplan.toml` vullen (per beeld: id, soort scene/object, onderwerp);
  2. `python run.py prompts` → `build/prompts.html` met kopieerknoppen;
  3. de gebruiker zet de beelden in `beelden/` (bestandsnaam = id);
  4. `python run.py check` en `python run.py all`.
  Ontbrekende beelden vallen terug op de standaardbeelden (Fluent Emoji, MIT), dus bouwen lukt altijd.
- Andere bronnen blijven mogelijk: stockfoto's via `src/stylize.py` (`assets.toml`), iconen via
  `src/fluent.py` of `src/icons.py`.
- Controleer na elke wijziging het resultaat: `python run.py deck` en open
  `build/cpu_overheat.pptx`, of bekijk de PNG's in `build/assets/` en `build/stijlbord.png`.

## Vertrouwelijkheid
- Zet geen klant-, personeels- of financiële gegevens in prompts, beelden of in `assets_src/`
  als die map naar een gedeelde repository gaat. `build/` en `beelden/` staan in `.gitignore`.
- Noem bronnen en licenties van toegevoegde foto's in `assets_src/BRONNEN.md`.

## Valkuilen
- Manim: gebruik `Text`, niet `Tex`/`MathTex` (LaTeX is meestal niet geïnstalleerd).
- python-pptx kent geen Morph; `morph()` in `src/build_deck.py` voegt de XML zelf toe.
  Objecten die moeten 'meebewegen' krijgen op elke slide dezelfde naam met `!!`-voorvoegsel.
- rembg downloadt bij eerste gebruik een model van GitHub. Is dat geblokkeerd, gebruik dan
  `background = "plain"` (egale achtergrond) of `"grabcut"`, of zet het `.onnx`-bestand
  handmatig neer en wijs `REMBG_HOME` ernaar.
