---
name: scqa-deck
description: Bouwt of herschrijft een PowerPoint-deck volgens SCQA (Situatie, Complicatie, Vraag, Antwoord) met python-pptx, inclusief Morph-overgangen, sprekersnotities en een ingebedde video. Gebruik dit wanneer een nieuwe casus in slides moet, of als teksten, volgorde of opmaak van het deck moeten veranderen.
---

# SCQA-deck bouwen

Het deck wordt volledig gegenereerd door `src/build_deck.py`. Pas daar teksten en
indeling aan; nooit het .pptx-bestand handmatig als bron gebruiken.

## Verhaallijn
1. **Titel**: het eindbeeld (de oplossing in één illustratie) en een titel van ten hoogste vijf woorden.
2. **Situatie**: herkenbaar en neutraal. Eén zin kop, twee regels toelichting.
3. **Complicatie**: hetzelfde beeld, maar met de spanning (kleur `cold`, element verschoven).
4. **Vraag**: alleen de vraag, groot, op een donker vlak.
5. **Antwoord**: een keten van 3–5 stappen met Phosphor-iconen; accent `heat` op de laatste stap.
6. **Resultaat**: één grafiek; de kop noemt de bevinding. Gesimuleerde data altijd als zodanig markeren.
7. **Video**: de Manim-video (zie skill `manim-explainer`).
8. **Kanttekeningen en volgende stap**: drie kolommen met icoon, kop en twee zinnen.

## Regels
- Koppen zijn volledige uitspraken ("Binnen zeven minuten ligt de deksel in de comfortzone"),
  geen labels ("Resultaten").
- Ten hoogste 25 woorden lopende tekst per slide; de rest in `notes(...)`.
- Kleuren alleen via `brand.py`. Lettertype via `b.FONT`.
- Morph: geef een object dat over slides heen moet bewegen op elke slide dezelfde naam
  (`picture(s, "!!kat", ...)`) en roep `morph(s)` aan op de slide waar het naartoe beweegt.
- Nieuwe slide: kopieer een bestaand blok in `build()`; gebruik `kicker()`, `text()`,
  `picture()`, `rect()` en `notes()`.

## Bouwen en controleren
```bash
python run.py assets     # als beelden zijn gewijzigd
python run.py deck       # -> build/cpu_overheat.pptx
```
Controleer daarna (in PowerPoint of via `soffice --headless --convert-to pdf`):
geen tekst die buiten zijn vak loopt, geen overlap tussen tekst en beeld, de video
speelt af en Morph werkt (alleen in PowerPoint 2019/365 zichtbaar).
