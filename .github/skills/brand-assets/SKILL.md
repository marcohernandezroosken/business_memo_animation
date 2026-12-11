---
name: brand-assets
description: Zet stockfoto's, eigen foto's of beelden uit Microsoft 365 Copilot om naar transparante PNG-assets in 2 of 3 huiskleuren (vlak, handgetekende inkt, lijn of duotone), en haalt Phosphor-iconen op in de huiskleuren. Gebruik dit bij elke vraag om beelden, illustraties, iconen of een andere 'look' voor slides of video.
---

# Huisstijl-assets maken

Dit project heeft geen beeldgenerator. Beelden ontstaan door bestaand materiaal
programmatisch te bewerken, zodat alles één beeldtaal heeft.

## 1. Bron kiezen
| Bron | Wanneer | Waar |
|---|---|---|
| Fluent Emoji 3D (MIT), standaardstijl | objecten en symbolen met Microsoft 365-uitstraling | `src/fluent.py`; bronnen in `assets_lib/fluent-emoji/`, extra via `python src/fluent.py --fetch <naam>` |
| Phosphor-iconen (MIT) | lijniconen in huiskleuren (stijl `silhouet`) | `src/icons.py`, namen op phosphoricons.com |
| Eigen vectoren | laptop, kat, thermometer, warmte | `src/illustrations.py` |
| Stockfoto | echte objecten, mensen, dieren | Unsplash/Pexels → `assets_src/` (licentie noteren in `assets_src/BRONNEN.md`) |
| M365 Copilot-beeld | iets dat niet als foto bestaat | gebruiker maakt het met `docs/m365-copilot-beeldprompts.md` → `assets_src/` |

Kies een foto met één duidelijk onderwerp, liefst op een rustige achtergrond, met het
onderwerp geheel in beeld.

Bestaat een object niet als Fluent-emoji, stel het dan samen uit onderdelen van bestaande
emoji (zie `laptop()` en `cat()` in `src/fluent.py`: onderdelen weglaten, afsnijden met een
clipPath, verloop vervangen). Houd de Fluent-verlopen intact; teken er geen vlakke vormen naast.
Fluent-beelden worden niet omgekleurd naar huiskleuren; de huiskleuren zitten in tekst, vlakken en accenten.

## 2. Stijl kiezen met een stijlbord (foto's en AI-beelden)
```bash
python run.py board assets_src/kat.jpg            # -> build/stijlbord.png
```
Bekijk `build/stijlbord.png` en kies met de gebruiker één stijl voor het hele deck:
- `flat`: 2–3 vlakke kleuren, zeefdruk-achtig. Rustig en zakelijk.
- `ink`: handgetekende inktlijn met één lichte vulkleur.
- `line`: alleen de lijn; goed op gekleurde vlakken.
- `duotone`: fotografisch, in twee kleuren.

## 3. In assets.toml vastleggen en bouwen
```toml
[[photo]]
name = "cat_cold"                # zelfde naam als een vector = vervangt die in deck en video
source = "assets_src/kat.jpg"
style = "flat"
colors = "ink,cold,tint"         # namen uit src/brand.py of hexcodes
background = "auto"              # auto | rembg | plain | grabcut | none
detail = 0.4                     # 0 = rustig, 1 = veel detail
sticker = 0                      # witte rand in px
```
```bash
python run.py assets
```
Losse proef zonder manifest:
`python run.py stylize assets_src/kat.jpg -o build/assets/test.png --style ink --colors ink,heat`

## 4. Controleren (verplicht)
Open de gemaakte PNG en controleer:
- de achtergrond is echt transparant en er zijn geen restjes langs de rand;
  anders een andere `background` proberen (`plain` voor AI-beelden op wit, `grabcut` als terugval);
- het aantal kleuren is 2 of 3 en de kleuren komen uit `brand.py`;
- het onderwerp is herkenbaar; zo niet, `detail` verhogen of een andere stijl kiezen;
- dezelfde stijl en kleurrollen worden overal in het deck gebruikt.

## Kleurrollen
Kies per asset: donkerste kleur = lijnen/schaduw (`ink`), middelste = accent
(`cold` in situatie en complicatie, `heat` in het antwoord), lichtste = vlak (`tint`, `warm_tint`).
Hetzelfde beeld in een koude en een warme variant vertelt het SCQA-verhaal zonder extra tekst.
