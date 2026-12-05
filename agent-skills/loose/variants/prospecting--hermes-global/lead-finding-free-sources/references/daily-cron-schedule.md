# Daily Cron Schedule (as of June 10, 2026)

| Time | Script | What It Does |
|------|--------|-------------|
| 6:00am | Email batch | Sends 50 personalized invites, CCs brian.lathe@outlook.com |
| 8:00am | legacy-nationwide.py | Fetches all 10 Legacy paid-obit sitemaps (~10K obituaries) |
| 8:30am | obit-llm-extractor.py | Processes Legacy entries (fetches pages, extracts survivors) |
| 9:00am | obit-miner-v2.py | Fetches ~59 Pioneer Press obituaries with full HTML |
| 9:15am | obit-llm-extractor.py | Processes Pioneer Press entries |
| 1:30pm | Daily summary | Reports to agent_reports table |

## 24/7 Background Scripts

- **oliabo-social-vetter** (every 30 min) — holehe on untested Edina emails
- **oliabo-deep-dive** (every 30 min) — Instagram/Twitter for verified leads
- **oliabo-vault-check** (every 30 min) — Reads vault email for directives
- **oliabo-inbox-check** (every 30 min) — Detects email replies → +10 quality

## Scripts

- `~/.hermes/scripts/legacy-nationwide.py` — Legacy.com sitemap scraper
- `~/.hermes/scripts/obit-miner-v2.py` — Pioneer Press scraper
- `~/.hermes/scripts/obit-llm-extractor.py` — Deceased/survivor extraction
- `~/.hermes/scripts/vet-emails.py` — holehe social vetter
- `~/.hermes/scripts/deep-dive.py` — Instagram/Twitter deep dive
- `~/.hermes/scripts/vault-check.py` — Vault email poller
- `~/.hermes/scripts/inbox-reply-check.py` — Reply detection
