# Agent Fleet — Command Structure

## Chain of Command

```
Brian
  └── Oliabo Lead (lead-scout-commander) — manages all scouts
        ├── Oliabo Edina — home base, Edina events
        ├── Oliabo Chicago — Chicago events (June 24)
        ├── Oliabo Nashville — Brentwood TN events (June 26)
        ├── Oliabo Atlanta — Roswell GA events (June 27, 10am)
        ├── Dr. Jerry Zoom — weekly Tuesday Zoom calls
        └── Oliabo Followup — opens/replies/engagement
```

## Agent Profiles (on k11-alpha)

| Agent | A2A ID | Profile Path |
|-------|--------|-------------|
| Edina | `oliabo-edina` | `/home/successbrian/.hermes/profiles/oliabo-edina/` |
| Chicago | `oliabo-chicago` | `/home/successbrian/.hermes/profiles/oliabo-chicago/` |
| Nashville | `oliabo-nashville` | `/home/successbrian/.hermes/profiles/oliabo-nashville/` |
| Atlanta | `oliabo-atlanta` | `/home/successbrian/.hermes/profiles/oliabo-atlanta/` |
| Dr. Jerry Zoom | `oliabo-drjerry-zoom` | `/home/successbrian/.hermes/profiles/oliabo-drjerry-zoom/` |
| Followup | `oliabo-followup` | `/home/successbrian/.hermes/profiles/oliabo-followup/` |
| Lead | `oliabo-lead` | `/home/successbrian/.hermes/profiles/oliabo-lead/` |

## Launching Agents

Each agent needs a Hermes session to come online:
```
hermes -p oliabo-lead       # fleet commander first
hermes -p oliabo-chicago
hermes -p oliabo-nashville
hermes -p oliabo-atlanta
hermes -p oliabo-drjerry-zoom
hermes -p oliabo-followup
```

## Foxtrot4 Scraping Infrastructure

All city scrapers configured on Foxtrot4 at `~/scraping-tools/`:
- `config/{city}.json` — per-city scraping config
- `docs/training_{city}.md` — per-city training doc
- `scripts/{city}/frazer-scraper.py` — Frazer CMS obit scraping
- `scripts/shared/npi-provider-scraper.py` — NPI provider scraping
- `scripts/shared/church-scraper.py` — church directory scraping
