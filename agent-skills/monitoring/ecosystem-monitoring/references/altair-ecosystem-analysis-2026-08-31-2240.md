# Altair Ecosystem Analysis — 2026-08-31 22:40 CDT

## Systems Checked

| System | Status | Key Metric |
|--------|--------|------------|
| **DealsDesk** | 🟢 Healthy | 209 new listings today (craigslist/ebay/jawa.gg), 37.8K total in DB. No steal-tier alerts (only 23-34% discounts, below threshold). |
| **PostgreSQL** | 🟢 Healthy | 8,754/8,754 outbox messages delivered, 0 pending. Writes succeeding. |
| **successbrian-svc** | 🟢 Perfect | 100% delivery rate last 24h. Telegram pipeline clean. |
| **Meghan** | 🟢 Running hot | 360 msgs/hr, last at 22:35. |
| **AnythingLLM** | 🟢 Up | Running on :3000, node process healthy. |
| **Memory** | 🟢 Comfortable | 15/90GB used, 75GB free. Swap: 23/200GB. |
| **Disk** | 🟡 Watch | 86% used, 252GB free. marketplace_listings at 37.8K rows since Jun 23. |
| **Load avg** | ⚠️ High | 28.46 — but from legitimate work, not zombies. |

## Fixes Applied

**Killed 26 zombie altair gateways** — the Aug 31 `--replace` flag pattern resurfaced. All 26 `gateway run --replace` processes terminated with `kill -9`. The surviving legitimate altair gateway (PID 19328, no `--replace` flag, running since Aug 30) is healthy and producing outbox activity.

Load avg 28.46 is driven by legitimate work:
- PostgreSQL bulk `vera_enrich` task completion (memory_writer running mass UPDATE on `people.tasks`)
- Ollama LLM server (55% CPU, 1142 min uptime — dealsdesk's local model)
- Playwright Chromium scrapers (typo_sniper active)

## Questions Pushed to Brian (priority=3)

1. **Disk cleanup** — marketplace_listings at 37.8K rows (Jun 23 → present). Purge pre-July rows to reclaim space?
2. **Zombie gateways** — 26 zombie altair gateways with `--replace` flag killed. Should I investigate root cause of recurrence or just keep killing them each cycle?

## Technical Notes

- **Zombie gateway kill pattern verified**: `pids=$(ps aux | grep 'gateway run --replace' | grep -v grep | awk '{print $2}')` then `echo "$pids" | xargs kill -9`. Confirmed 0 remaining.
- **`systemctl start altair-gateway` failed**: "Unit altair-gateway.service could not be found" — the gateway runs as a plain background process, not a systemd unit. Do NOT assume all profile gateways have systemd units.
- **successbrian-svc delivery**: 8,754/8,754 delivered in 24h, 0 pending. Redis queue length returned 0 after push (daemon consumed immediately).
- **Meghan outbox**: 360 msgs/hr is high but consistent — confirmed as legitimate cycle output, not spam (different from Aug 31 morning idle-cycle issue).
- **Top CPU consumers** (legitimate): psql UPDATE at 150% CPU (memory_writer bulk task completion), postgres backend at 81%, holehe email validation at 51%, ollama at 55%, playwright at 8%.
