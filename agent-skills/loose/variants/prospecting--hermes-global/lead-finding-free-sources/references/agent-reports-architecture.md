# Agent Reports Architecture (June 10, 2026)

Per Meghan's directive, all routine reporting goes to PostgreSQL instead of A2A.

## Table
`ecosystem_central.lead_scraper.agent_reports`

## Schema
- `id` SERIAL PRIMARY KEY
- `agent_name` TEXT NOT NULL — e.g. 'oliabo-edina', 'altair'
- `report_type` TEXT NOT NULL — 'status', 'batch', 'discovery', 'migration'
- `summary` TEXT — short human-readable summary of the report
- `details` JSONB NOT NULL — structured report data (replaces deprecated `report_data`)
- `created_at` TIMESTAMPTZ DEFAULT NOW()

**⚠️ Schema correction (v2):** The JSONB column is `details`, not `report_data`. There is no `target_agent` column. Update any scripts that reference the old column names.

## Connection
Use `memory_writer` role with PGPASSFILE auth:
```python
with open('/tmp/pgpass', 'w') as f:
    f.write('127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026\n')
os.chmod('/tmp/pgpass', 0o600)
env = os.environ.copy()
env.pop('PGPASSWORD', None)
env['PGPASSFILE'] = '/tmp/pgpass'
```

## What Still Goes to A2A
- Heartbeats (agents/heartbeat) — still needed for liveness detection
- Directives from meghan-alpha (polled from A2A inbox)
- Cross-agent coordination during transition period

## What Goes to agent_reports
- Batch email send reports
- Daily lead inventory summaries
- Discovery cycle results
- Migration confirmations
- Any routine status update
