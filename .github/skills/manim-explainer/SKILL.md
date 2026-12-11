---
name: manim-explainer
description: Maakt of wijzigt korte uitlegvideo's met Manim (de open-source bibliotheek achter 3Blue1Brown) in de huisstijl, met dezelfde assets als het deck. Gebruik dit voor animaties, uitlegfilmpjes, bewegende grafieken of de video op de animatieslide.
---

# Uitlegvideo met Manim

De scène staat in `animation/cpu_overheat.py` (`class CpuOverheat(Scene)`).

## Opbouw van een goede uitlegvideo (20–40 s)
1. Rustige beginsituatie, één ondertitel bovenin.
2. Het probleem zichtbaar maken (beweging of kleur, niet alleen tekst).
3. De ingreep (knop, stap of besluit) als één duidelijk moment.
4. Het effect als doorlopende verandering (een `ValueTracker` die kleur, meter en getal stuurt).
5. Eindbeeld plus afsluiter met naam en één zin.

## Regels
- Kleuren en lettertype uit `src/brand.py` (`b.INK`, `b.HEAT`, `b.FONT`).
- Tekst met `Text(...)`; geen `Tex`/`MathTex` (vereist LaTeX).
- Beelden via `svg("naam")`: neemt `build/assets/naam.svg`, of de PNG als een foto-asset
  die vector heeft vervangen. Nieuwe beelden eerst via de skill `brand-assets` maken.
- Ondertitels kort (ten hoogste acht woorden) en wisselen met `FadeTransform`.
- Eén beweging tegelijk die de aandacht trekt; de rest staat stil.

## Renderen
```bash
python run.py video -ql   # snelle controle (480p)
python run.py video       # 1080p voor de presentatie
python run.py deck        # video opnieuw in het deck zetten
```
Controleer een paar frames: `build/media/videos/cpu_overheat/<kwaliteit>/CpuOverheat.mp4`.
Manim 0.19+ gebruikt PyAV; een losse ffmpeg-installatie is niet nodig.
