# CPU OverHeat — een presentatie met open-source gereedschap

Een humoristische, fictieve casus als proeftuin voor een presentatiestijl:
collega's werken thuis, de kat heeft het koud, en de tool **CPU OverHeat**
maakt de dichtgeklapte werklaptop warm genoeg om op te slapen.

Alles wordt met code gemaakt uit eigen en open-source materiaal; er zijn geen
AI-gegenereerde pixels en geen bedrijfsgegevens gebruikt.

## Wat het oplevert

| Bestand | Wat | Gemaakt met |
|---|---|---|
| `build/assets/*.svg/.png` | Illustraties: laptop (koud/warm), kat (koud/slapend), warmte, sneeuw, thermometers | handgeschreven SVG + `cairosvg` |
| `build/assets/chart_warmup.png` | Opwarmcurve met comfortzone (gesimuleerd, staat in de grafiek vermeld) | `matplotlib` |
| `build/media/.../CpuOverheat.mp4` | Uitlegvideo van 25 seconden | `Manim` (de bibliotheek achter 3Blue1Brown) |
| `build/cpu_overheat.pptx` | SCQA-deck van 8 slides met Morph-overgangen, sprekersnotities en ingebedde video | `python-pptx` |
| `docs/experimenteerbord.html` | Interactief bord met suggesties voor vervolgexperimenten | HTML/JS, geen afhankelijkheden |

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

```bash
make setup          # virtuele omgeving + pakketten (requirements.txt)
make all            # illustraties, grafiek, video (1080p) en deck
make video QUALITY=-ql   # snelle testversie van de video
make preview        # PDF-voorbeeld via LibreOffice
```

Manim heeft systeembibliotheken nodig (Cairo, Pango, ffmpeg); zie
<https://docs.manim.community/en/stable/installation.html>. LaTeX is niet nodig.

## Aanpassen

- **Huisstijl**: alle kleuren en het lettertype staan in `src/brand.py`.
  Inter is open source (SIL OFL); staat het niet op de presentatielaptop, kies dan
  een systeemletter.
- **Teksten**: in `src/build_deck.py` (slides en sprekersnotities) en
  `animation/cpu_overheat.py` (ondertitels van de video).
- **Echte metingen**: vervang `simulate()` in `src/make_chart.py`.

## Licenties

De illustraties en code in deze map zijn eigen werk. Gebruikte pakketten:
python-pptx (MIT), Manim (MIT), matplotlib (PSF-achtig), CairoSVG (LGPL),
Pillow (MIT-CMU), ffmpeg (LGPL/GPL). Controleer bij toegevoegde stockfoto's,
iconen of geluiden altijd de licentie voor intern gebruik.

De casus is fictief en bedoeld als grap; een laptop bewust warm laten draaien is
geen advies (zie slide 8).
