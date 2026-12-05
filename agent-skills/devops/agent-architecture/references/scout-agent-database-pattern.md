# Scout Agent with Own Database Pattern

Reusable pattern for building agents that maintain their own domain-specific PostgreSQL tables, run lightweight Python scouts, and sync to `people_unified`.

**Used by:** OneTrade Crypto Intelligence (Aug 2026)

## When To Use

When an agent needs:
- Structured tracking of domain entities (projects, people, events) beyond what `people_unified` provides
- Automated multi-source data gathering (web scraping, APIs)
- Historical record-keeping with audit trail (scout_runs table)
- Cross-ecosystem visibility via `people_unified` sync

NOT for simple research agents that only write to `knowledge_bridge`.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    ecosystem_central                     │
│  ┌──────────────┐  ┌───────────────┐  ┌──────────────┐  │
│  │crypto_projects│  │crypto_       │  │crypto_intel   │  │
│  │              │  │influencers   │  │_log           │  │
│  └──────┬───────┘  └───────┬───────┘  └──────┬───────┘  │
│         │                  │                  │          │
│  ┌──────┴──────────────────┴──────────────────┴───────┐  │
│  │         crypto_scout_runs (audit trail)             │  │
│  └────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
         ▲                          │
         │ write                    │ sync
         │                          ▼
┌────────┴──────────┐    ┌─────────────────────┐
│  crypto_intel_    │    │   people_unified    │
│  scout.py         │    │   .lead table       │
│  (hourly cron)    │    │   (8 synced)        │
└───────────────────┘    └─────────────────────┘
```

## Table Design Principles

1. **GIN indexes on JSONB and array columns** — enables queries on metadata, founder_names[], associated_projects[]
2. **Foreign keys for cross-table links** — `people_unified_id` links back to `people_unified.lead`
3. **Audit trail table** (`*_scout_runs`) — every scout execution logged with timing, sources checked, discoveries
4. **Join table for many-to-many** — `crypto_project_influencers` with relationship type
5. **CHECK constraints for enums** — status, threat_level, intel_type, severity all constrained
6. **`last_scouted_at` timestamps** — tracks freshness of each record

## Script Architecture

### Scout Script (`*_intel_scout.py`)
- **Input:** Source URLs/APIs
- **Processing:** Scrape → dedup (MD5 hash of source_url + summary) → extract entities → insert intel_log
- **Output:** `crypto_intel_log` rows + processed entity matches → `crypto_projects`/`crypto_influencers`
- **Graceful degradation:** Failed sources don't block the pipeline; errors logged to scout_runs
- **Runtime target:** <10s for full cycle (so it fits in a 1-minute cron window)

### Seed Script (`*_intel_seed.py`)
- One-shot, idempotent (checks for existing records before insert)
- Extracts from `knowledge_bridge` reports or other existing data
- Links projects↔influencers after both tables are populated

### People Sync Script (`*_people_sync.py`)
- Maps domain entities to `people_unified.lead` fields
- Uses fresh connection per record to avoid transaction cascade failures
- Sets `pipeline` and `source` fields for filtering in people_unified

## Cron Setup

```bash
# Scout (on the hour)
hermes cron create --profile <profile> --name <name>_scout \
  --script <name>_scout.py --no-agent '0 * * * *'

# Sync (5 min after scout)
hermes cron create --profile <profile> --name <name>_sync \
  --script <name>_sync.py --no-agent '5 * * * *'
```

Key: `--no-agent --script` mode runs Python directly — no LLM, no session, sub-second startup. Scripts must be in `~/.hermes/scripts/`.

## Pitfalls

1. **`people_unified` has no `people_people` table** — the correct target is `lead` with fields: `full_name`, `notes`, `city`, `score`, `pipeline`, `source`, `status`. Check schema before coding sync.

2. **psycopg2 transaction cascade** — one failed INSERT aborts the entire connection. Use fresh connections per record or savepoints. Do NOT use one connection with try/except per record without savepoints.

3. **`hermes cron create` rejects absolute script paths** — scripts MUST be in `~/.hermes/scripts/`. The error message tells you this, but it's easy to miss on first attempt.

4. **Some sources block curl/requests** — Investigations.org returns 403. Nitter may be unstable. Design scouts to degrade gracefully: log failures, don't abort.
