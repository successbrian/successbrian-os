# Telemetry Contract — All SBOS Systems

**Established:** Jul 30, 2026 | **Enforced by:** Lyra (Python daemon)

## Rule

Every system that runs in the ecosystem MUST report production statistics to `ecosystem_central.telemetry.system_reports` on a fixed cadence. No exceptions. No stray production.

## Schema

```sql
CREATE SCHEMA IF NOT EXISTS telemetry;

CREATE TABLE telemetry.system_reports (
    id BIGSERIAL PRIMARY KEY,
    system_name TEXT NOT NULL,
    report_ts TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expected_next_ts TIMESTAMPTZ,
    metrics JSONB NOT NULL DEFAULT '{}',
    status TEXT DEFAULT 'ok',
    message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_system_reports_name_ts ON telemetry.system_reports(system_name, report_ts DESC);
```

## Required Metrics Shape

```json
{
    "vera_enriched": 347,
    "people_discovered": 12,
    "invites_sent": 89,
    "errors": 2
}
```

Each system populates what applies. Even if all counters are 0, report anyway. **Silence IS the alert.**

## Cadence

| System | Report Every |
|--------|-------------|
| K11-Alpha | 5 min |
| Gamma (future) | 5 min |
| Beta (future) | 5 min |
| Any new system | ≤15 min |

## Lyra Watch Protocol

| Staleness | Action |
|-----------|--------|
| <30 min | OK |
| 30-60 min | STALE — increment counter |
| > expected_next | OVERDUE — query system directly |
| >2 hours | SILENT — Telegram alert, investigation task |

1. A2A query: `{"method": "system/status", "params": {}}`
2. No response → check systemd unit, ping host
3. Still dead → create improvement task, Telegram alert
4. Log to agent_dreams for post-mortem
