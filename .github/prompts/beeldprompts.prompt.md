---
description: Stel het beeldplan op en maak prompts voor Microsoft 365 Copilot.
agent: agent
---

Gebruik de skill `ai-beeldprompts`.

Casus of wens: ${input:wens:Wat moeten de beelden laten zien? (bijv. thuiswerker achter bureau met kat, monitor en laptop)}

1. Werk `beeldplan.toml` bij: scènes voor de slides en losse objecten voor de animatie.
2. Draai `python run.py prompts`.
3. Geef mij daarna een korte lijst: welke beelden, in welke volgorde, en onder welke naam ik ze
   in `beelden/` moet opslaan. Verwijs naar `build/prompts.html` voor de kopieerknoppen.
