# Sep 15 2026 — GitHub Clone + Git Log Run

## Context
GitHub Search API rate-limited (403 on contributor endpoint). Reddit/Twitter blocked. YouTube yielded only known channels. Git clone + git log was the only net-new source.

## Results
- 10 new people inserted into people_unified (IDs 290628364-290628373)
- 8 new emails (2 were ON CONFLICT DO NOTHING — already linked to existing persons)
- 5/10 targets already existed in other pipelines (msv_relative, fec_donor, options-scout, yc_founder)

## Cloned Repos & Prospects

| Repo | Prospects |
|------|-----------|
| jgarzik/cpuminer | Jeff Garzik, Christian Ludwig, Florian Leger, Glenn Murray |
| oleganza/CoreBitcoin | Jorge Garcia, Oleg Andreev, Joel Klabo |
| aave/aave-v3-core | Dimitris Apostolou |
| jesse-ai/jesse | Jorge Correa, Morteza Koohgard |
| opynfinance/GammaProtocol | Alexis Gauba, Cruz Molina |

## Key Learnings
1. Medium repos (<5K commits) give best signal/noise for clone approach
2. Depth 50 sufficient for author extraction
3. Cross-pipeline dedup critical (5/10 already existed)
4. DeFi/Ethereum repos yield more diverse email domains than Bitcoin core
5. execute_code blocked in cron mode — all scripts via terminal
6. Second brain table is in ecosystem_central.altair, NOT altair DB as SOUL.md says