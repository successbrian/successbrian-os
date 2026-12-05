---
name: production-reaction-engine
description: Auto-reactions for production metric alerts
---

# DB Schema Routing Trap (Sep 16 2026)

The tables production_alerts, successbrian_outbox, and production_hourly live in ecosystem_central, NOT altair. Querying altair returns relation does not exist errors which can cause incorrect SILENT decisions. Always use: PGPORT=5432 psql -h /var/run/postgresql -U successbrian -d ecosystem_central. Verify with SELECT current_database() before running any verification queries. The production_reactions.py script itself connects to ecosystem_central. SOUL.md altair shortcut is for second-brain schema only, not production metrics.