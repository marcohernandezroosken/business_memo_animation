---
description: Zet een foto of Copilot-beeld uit assets_src/ om naar een transparante PNG in de huisstijl.
agent: agent
---

Gebruik de skill `brand-assets`.

Bronbestand: ${input:bron:Pad in assets_src/, bijv. assets_src/kat.jpg}
Assetnaam: ${input:naam:Naam in assets.toml, bijv. cat_cold}

1. Maak een stijlbord van de bron (`python run.py board <bron>`) en toon de vier stijlen.
2. Vraag welke stijl en welke 2 of 3 kleuren uit `src/brand.py` gebruikt moeten worden.
3. Voeg een `[[photo]]`-blok toe aan `assets.toml`, draai `python run.py assets`
   en controleer transparantie, randen en kleuraantal.
4. Noteer bron en licentie in `assets_src/BRONNEN.md`.
