### Reference Files
- [`references/hub-fleet-state.md`](references/hub-fleet-state.md) — A2A hub fleet composition, orchestrator reachability, and known hub quirks
- [`references/atlanta/2026-07-12-cycle-results.md`](references/atlanta/2026-07-12-cycle-results.md) — Cumulative cycle logs for Jul 12 (cycles C99, C106, C113)

### Scripts
- [`scripts/atlanta/oliabo-atlanta-cycle.py`](scripts/atlanta/oliabo-atlanta-cycle.py) — Re-runnable A2A scout cycle script for the Atlanta agent (absolute paths, cron-safe, includes full pipeline audit + score distributions + event checks)
- `/home/successbrian/a2a-atlanta-cycle.py` — Deployed production copy (should mirror canonical script)

### Cycle Log Convention
Cycle logs accumulate in `references/atlanta/` as dated markdown files. Each file covers one calendar day with sections per cycle. Append new cycles rather than creating per-cycle files — this keeps the history searchable without fragmenting the reference tree.