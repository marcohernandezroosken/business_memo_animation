# Beeldprompts voor Microsoft 365 Copilot

GitHub Copilot maakt in dit project geen beelden. Wilt u een beeld laten genereren,
doe dat dan in Microsoft 365 Copilot (chat of Designer) en zet de download in
`assets_src/`. De pipeline (`src/stylize.py`) knipt het onderwerp uit en zet het
in de huiskleuren. De prompt hoeft dus alleen een **schoon, eenvoudig onderwerp op een
egale achtergrond** op te leveren; de kleuren past de code daarna aan.

## Vaste stijlprompt (altijd meesturen)

> Flat vector illustration, single subject, centered, full subject visible with margin,
> plain pure white background, no shadow on the background, no text, no letters, no logo,
> no frame, maximum three colors: near-black #16181d, one accent color, one light tint,
> large simple shapes, minimal detail, no gradients, no texture, calm and professional
> editorial style, side view.

Vervang de hexcode door uw eigen inktkleur zodra de huiskleuren bekend zijn. Engelse
prompts geven bij de meeste beeldmodellen stabielere resultaten.

## Onderwerpen voor de kattencasus

| Bestand in `assets_src/` | Onderwerp (vóór de stijlprompt plakken) |
|---|---|
| `kat_zittend.png` | A domestic cat sitting upright, seen from the side, tail wrapped around its paws, slightly hunched as if cold. |
| `kat_slapend.png` | A domestic cat curled up asleep in a tight round shape, seen from the side, eyes closed. |
| `laptop_dicht.png` | A closed thin laptop lying flat, seen from slightly above at a three-quarter angle. |
| `thuiswerkplek.png` | A tidy home office desk with a closed laptop and a desk lamp, seen from the front, no people. |
| `collega_thuis.png` | A person working at a kitchen table from home, seen from the side, simple shapes, no facial details. |

## Verwerken

```bash
python run.py board assets_src/kat_zittend.png     # stijlbord: kies flat, ink, line of duotone
```
Leg de keuze vast in `assets.toml`, bijvoorbeeld:
```toml
[[photo]]
name = "cat_cold"
source = "assets_src/kat_zittend.png"
style = "flat"
colors = "ink,cold,tint"
background = "plain"      # AI-beelden op wit: 'plain' is snel en exact
detail = 0.5
```
```bash
python run.py assets && python run.py video -ql && python run.py deck
```

## Tips
- Vraag om **één** onderwerp per beeld; samengestelde scènes stelt u in het deck samen.
- Krijgt u toch een achtergrond of schaduw, vraag dan om "isolated on pure white".
- Maak beide toestanden van hetzelfde onderwerp in één sessie, zodat de stijl gelijk blijft
  ("same cat, same style, now curled up asleep").
- Controleer de gebruiksvoorwaarden van uw organisatie voor AI-beelden in interne presentaties
  en noteer elk beeld in `assets_src/BRONNEN.md`.
