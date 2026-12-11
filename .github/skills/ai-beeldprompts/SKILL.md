---
name: ai-beeldprompts
description: Bepaalt welke beelden een presentatie nodig heeft en schrijft per beeld een prompt voor Microsoft 365 Copilot in beeldplan.toml. De gebruiker genereert de beelden zelf, slaat ze op in beelden/, en de Python-scripts bouwen er slides en animatie mee. Gebruik dit bij elke vraag om (nieuwe, mooiere of andere) beelden, illustraties of scènes.
---

# AI-beelden via prompts voor M365 Copilot

GitHub Copilot genereert in dit project **geen** beelden. Uw taak is het beeldplan en de
prompts; de gebruiker maakt de beelden in Microsoft 365 Copilot en zet ze in `beelden/`.

## 1. Beeldplan opstellen (`beeldplan.toml`)
Ga uit van de SCQA-lijn en de animatie. Er zijn twee soorten beelden:
- **`scene`** (16:9): een volledige illustratie per slide, bijv. thuiswerker achter het bureau
  met kat, monitor en laptop. Perspectief en stijl kloppen dan binnen het beeld. De ids
  `scene_titel`, `scene_situatie`, `scene_complicatie` en `scene_antwoord` worden automatisch
  op de rechterhelft van de bijbehorende slide gezet.
- **`object`** (1:1, op wit): losse onderwerpen die in de animatie bewegen. De achtergrond
  wordt automatisch weggehaald. De ids `cat_cold`, `cat_sleeping`, `laptop_cold` en `laptop_warm`
  vervangen de standaardbeelden in deck en video.

Andere ids mogen ook, maar dan moet `src/build_deck.py` of `animation/cpu_overheat.py`
ze ook gebruiken.

## 2. Goede prompts schrijven
- Het veld `onderwerp` beschrijft alleen **wat** er te zien is: onderwerp, houding,
  kijkrichting, licht, sfeer. Stijl, kleuren, camera en 'op wit' komen automatisch uit `[stijl]`.
- Eén onderwerp per object. Noem de kijkrichting expliciet ("seen from the side facing right").
- Laat in scènes de linkerkant rustig: daar komt de tekst van de slide.
- Houd personages gelijk over beelden heen. Herhaal kenmerken ("the same grey tabby cat",
  "a professional adult in a navy sweater").
- Geen tekst, logo's, merknamen of herkenbare echte personen. Geen vertrouwelijke details
  uit de echte casus in prompts: beschrijf het generiek.
- Schrijf in het Engels; beeldmodellen volgen dat stabieler.

## 3. Prompts klaarzetten en overdragen
```bash
python run.py prompts      # -> build/prompts.html (kopieerknoppen) en build/prompts.md
```
Zeg de gebruiker:
- open `build/prompts.html`;
- werk de prompts in volgorde af in één Copilot-gesprek;
- sla elk beeld op als `beelden/<id>.png`.

## 4. Na het genereren
```bash
python run.py check        # wat is binnen, wat ontbreekt
python run.py all          # beelden verwerken, video en deck bouwen
```
Bekijk daarna:
- `build/assets/<id>.png`: is het object netjes uitgeknipt? Zo niet, zet `uitknippen = "rembg"`
  of `"grabcut"` bij dat beeld in het plan;
- het deck: staat de scène goed op de slide?

Past een beeld niet, verbeter dan alleen die ene prompt en laat de gebruiker dat beeld opnieuw maken.
