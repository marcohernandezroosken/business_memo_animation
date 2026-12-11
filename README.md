# CPU OverHeat — een presentatie met open-source gereedschap

Een humoristische, fictieve casus als proeftuin voor een presentatiestijl:
collega's werken thuis, de kat heeft het koud, en de tool **CPU OverHeat**
maakt de dichtgeklapte werklaptop warm genoeg om op te slapen.

Alles wordt met code gemaakt uit eigen en open-source materiaal; er zijn geen
AI-gegenereerde pixels en geen bedrijfsgegevens gebruikt.

## Wat het oplevert

| Bestand | Wat | Gemaakt met |
|---|---|---|
| `build/assets/*.png` (stijl `fluent`, standaard) | Microsoft Fluent Emoji 3D (MIT). Wat niet bestaat, is uit Fluent-onderdelen samengesteld: dichte laptop (koud/warm), liggende kat, thermometer met sneeuwvlok/vlam | `src/fluent.py`, bronnen in `assets_lib/fluent-emoji/` |
| `build/assets/*.svg/.png` (stijl `silhouet`) | Illustraties als rustige silhouetten: laptop (koud/warm), kat (zittend/slapend), warmte, sneeuw, thermometers | handgeschreven SVG + `cairosvg` |
| `build/assets/icons/*.png` | Phosphor-iconen (duotone) in de huiskleuren | `src/icons.py` |
| `build/assets/photo_*.png` | Foto of AI-beeld, uitgeknipt en gestileerd in 2–3 huiskleuren | `src/stylize.py` (rembg, OpenCV) |
| `build/stijlbord.png` | Eén bronbeeld in alle stijlen naast elkaar, om te kiezen | `python run.py board ...` |
| `build/assets/chart_warmup.png` | Opwarmcurve met comfortzone (gesimuleerd, staat in de grafiek vermeld) | `matplotlib` |
| `build/media/.../CpuOverheat.mp4` | Uitlegvideo van 25 seconden | `Manim` (de bibliotheek achter 3Blue1Brown) |
| `build/cpu_overheat.pptx` | SCQA-deck van 8 slides met Morph-overgangen, sprekersnotities en ingebedde video | `python-pptx` |
| `docs/experimenteerbord.html` | Interactief bord met suggesties voor vervolgexperimenten | HTML/JS, geen afhankelijkheden |

## Werkwijze met AI-beelden (Microsoft 365 Copilot)

GitHub Copilot maakt geen beelden; het schrijft de prompts. U genereert de beelden zelf.

```bash
python run.py prompts   # 1. build/prompts.html: één prompt per beeld, met kopieerknop
                        # 2. plak in M365 Copilot, sla op als beelden/<id>.png
python run.py check     # 3. wat is binnen, wat ontbreekt
python run.py all       # 4. beelden verwerken, video en deck bouwen
```

- `beeldplan.toml` bevat de lijst met beelden, de gezamenlijke stijlregel (met de kleuren uit
  `src/brand.py`) en per beeld het onderwerp. GitHub Copilot vult dit met de skill `ai-beeldprompts`.
- **Scènes** (`scene_titel`, `scene_situatie`, `scene_complicatie`, `scene_antwoord`) komen op de
  rechterhelft van de slides; **objecten** (`cat_cold`, `cat_sleeping`, `laptop_cold`, `laptop_warm`)
  worden uitgeknipt en vervangen de standaardbeelden in deck en video.
- Ontbreekt een beeld, dan valt alles terug op de standaardbeelden. Ontbreekt alleen
  `laptop_warm`, dan maakt de code die uit `laptop_cold` met een oranje gloed.
- `beelden/` wordt niet gecommit, zodat beelden van een vertrouwelijke casus lokaal blijven.

## Opbouw van het deck (SCQA)

1. Titel: het eindbeeld, kat op warme laptop
2. **S**ituatie: thuiswerken, laptop dicht, bureau koud
3. **C**omplicatie: de kat heeft het koud (zelfde beeld, kat schuift dichterbij via Morph)
4. **V**raag: grote typografie op donker vlak
5. **A**ntwoord: stappenketen; de kat "springt" via Morph op de laptop
6. Resultaat: opwarmcurve
7. De video
8. Kanttekeningen (energie, hardware, beleid) en volgende stap

Morph werkt in PowerPoint 2019/365: objecten met dezelfde naam (`!!kat`, `!!laptop`,
`!!thermo`) worden tussen slides vloeiend verplaatst. Oudere versies en
LibreOffice tonen een gewone fade.

## Gebruik

Werkt op Windows, macOS en Linux; `make` is niet nodig.

```bash
python run.py setup                 # virtuele omgeving + pakketten (requirements.txt)
python run.py all                   # assets, video (1080p) en deck
python run.py video -ql             # snelle testversie van de video
python run.py board assets_src/kat.jpg    # stijlbord van een eigen beeld
```

Manim heeft Cairo en Pango nodig; op Windows en macOS zitten die in de pip-wheels.
ffmpeg en LaTeX zijn niet nodig.

## Beelden: van foto of AI-beeld naar huisstijl

```
assets_src/ (stockfoto, eigen foto of M365 Copilot-beeld)
   └─ src/stylize.py: achtergrond weg (rembg | plain | grabcut)
                      → stijl: flat | ink (handgetekend) | line | duotone, in 2–3 huiskleuren
                      → transparante PNG (optioneel SVG via vtracer)
        └─ assets.toml bepaalt welk beeld waar komt → deck en video
```

- Een `[[photo]]` in `assets.toml` met dezelfde naam als een vector (bijvoorbeeld `cat_cold`)
  vervangt die vector in deck én video, zonder codewijziging.
- Prompts voor Microsoft 365 Copilot staan in `docs/m365-copilot-beeldprompts.md`.
- Het rembg-model wordt bij het eerste gebruik van GitHub gedownload. Is dat op de
  werklaptop geblokkeerd, gebruik dan `background = "plain"` (beelden op wit) of
  `"grabcut"`, of zet het `.onnx`-bestand neer en wijs `REMBG_HOME` ernaar.
- Phosphor-iconen worden één keer van het npm-register gehaald naar `vendor/phosphor`.

## GitHub Copilot

| Bestand | Rol |
|---|---|
| `.github/copilot-instructions.md` | Projectregels, altijd actief |
| `.github/agents/presentatie-bouwer.agent.md` | Agent: van casus naar deck, video en assets |
| `.github/skills/ai-beeldprompts/` | Skill: beeldplan en prompts voor M365 Copilot |
| `.github/skills/brand-assets/` | Skill: foto → asset in huisstijl, iconen |
| `.github/skills/scqa-deck/` | Skill: SCQA-deck met python-pptx en Morph |
| `.github/skills/manim-explainer/` | Skill: uitlegvideo in Manim |
| `.github/prompts/*.prompt.md` | `/nieuwe-casus` en `/asset-uit-foto` in VS Code |
| `AGENTS.md` | Verwijzing voor andere agents |

Of skills en custom agents beschikbaar zijn, hangt af van de Copilot-versie en het beleid
van uw organisatie. De `copilot-instructions.md` werkt in elk geval.

## Aanpassen

- **Beeldstijl**: `ASSET_STYLE` in `src/brand.py`: `"fluent"` (3D, Microsoft-uitstraling) of
  `"silhouet"` (vlak, in de huiskleuren). Extra Fluent-emoji: `python src/fluent.py --fetch <naam>`
  (namen op icon-sets.iconify.design/fluent-emoji); de bronbestanden worden meegeleverd, dus
  op de werklaptop is geen download nodig.

- **Huisstijl**: alle kleuren en het lettertype staan in `src/brand.py`.
  Inter is open source (SIL OFL); staat het niet op de presentatielaptop, kies dan
  een systeemletter.
- **Teksten**: in `src/build_deck.py` (slides en sprekersnotities) en
  `animation/cpu_overheat.py` (ondertitels van de video).
- **Echte metingen**: vervang `simulate()` in `src/make_chart.py`.

## Licenties

De illustraties en code in deze map zijn eigen werk. Gebruikte pakketten:
python-pptx (MIT), Manim (MIT), matplotlib (PSF-achtig), CairoSVG (LGPL),
Pillow (MIT-CMU), OpenCV (Apache 2.0), rembg (MIT), vtracer (MIT),
Phosphor Icons (MIT), Microsoft Fluent Emoji (MIT), scikit-image-testfoto 'chelsea' (CC0). Controleer bij toegevoegde stockfoto's,
iconen of geluiden altijd de licentie voor intern gebruik.

De casus is fictief en bedoeld als grap; een laptop bewust warm laten draaien is
geen advies (zie slide 8).
