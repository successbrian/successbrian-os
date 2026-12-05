# Bus Brief Data-Source Corrections (Aug 13, 2026)

Verified during a Thursday bus-report run. These correct two schema/location traps in the main SKILL.md and `bus-brief-compilation-guide.md`.

## 1. knowledge_bridge — correct DB/schema

The live health bridge is **`ecosystem_central.altair.knowledge_bridge`** (schema `altair`, DB `ecosystem_central`), NOT `altair.knowledge_bridge` in the `altair` DB.

- The `altair` DB has a *different* table, `public.knowledge_bridge`, which is the OLD vera/Gemini-search bridge — columns `id, target, source, message, created_at`. It is NOT the health bridge.
- Querying `altair.knowledge_bridge` in the `altair` DB throws `relation "altair.knowledge_bridge" does not exist`.

Real health-bridge schema (ecosystem_central.altair.knowledge_bridge):
`id, sender, target, subject, body, urgency, created_at, read_at`.
`target` is comma-separated (e.g. `meghan,altair,lyra`) — filter `ILIKE '%altair%'`, not `= 'altair'`.

Correct query:
```sql
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
  SELECT id, sender, target, subject, urgency, created_at
  FROM altair.knowledge_bridge
  WHERE read_at IS NULL
    AND urgency IN ('critical','important')
    AND (target IN ('all','altair') OR target ILIKE '%altair%')
  ORDER BY CASE urgency WHEN 'critical' THEN 1 ELSE 2 END, created_at DESC
  LIMIT 10;
"
```

Senders are multi-agent (`enrichment-monolith`, `watchdog`, `mavity-zero`, `altair`, `aggregator_daemon`) — not just Lyra. Two recurring patterns to recognize before flagging anything to Brian:

- **Watchdog "vera-enricher.service is NOT active"** — vera-enricher is a *cycle* service that exits gracefully (`Queue exhausted after 5 cycles, exiting`) when no pending tasks remain. "Inactive" = healthy idle, NOT a crash. Watchdog re-restarts it every ~5 min regardless → pure noise.
- **"MSV" = MenStoppingViolence.org** people/obituary scraper (`msv-scraper@1-4`, `msv-firefox@1-4`). An "MSV Stuck Alert" (all browser workers stale, `lookup_throughput_zero`, large pending backlog) is a real stall — likely a Cloudflare block, not a simple service restart.

## 2. opportunity_mine — three tables, different schemas

Three `opportunity_mine` tables exist with DIFFERENT schemas. Check columns before querying.

| Table | Rows | Schema note |
|-------|------|-------------|
| `llm_trainer.altair.opportunity_mine` | ~400+ | `source, opportunity_type, title, data_snapshot, potential_revenue(text), status` — the LIVE arbitrage/high-value feed (bulk_arbitrage, gpu_arbitrage, high_value_flip) |
| `altair.public.opportunity_mine` | 2 (stale) | `source_agent, opportunity_type, title, description, potential_value(numeric), confidence` — real-estate-lead's own table |
| `ecosystem_central.*.opportunity_mine` | 30-60 | lead_scraper / altair / public variants |

The "real-estate-intel high-value finds" step should query `llm_trainer.altair.opportunity_mine` sorted by `discovered_at DESC` — that's where overnight arbitrage (GPU flips, liquidation pallets) actually lands.

```sql
psql -h 127.0.0.1 -U successbrian -d llm_trainer -c "
  SELECT id, source, opportunity_type, title, potential_revenue, status, discovered_at
  FROM altair.opportunity_mine
  WHERE discovered_at::date >= CURRENT_DATE - INTERVAL '4 days'
  ORDER BY discovered_at DESC LIMIT 8;
"
```
