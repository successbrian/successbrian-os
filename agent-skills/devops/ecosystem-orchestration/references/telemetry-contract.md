# Telemetry Contract — Full Schema

Every system in the SBOS ecosystem must report production stats to this table on a fixed cadence (5-60 min). No exceptions.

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

CREATE VIEW telemetry.system_status AS
SELECT 
    system_name,
    MAX(report_ts) AS last_report,
    MAX(expected_next_ts) AS next_expected,
    CASE 
        WHEN MAX(report_ts) < NOW() - INTERVAL '2 hours' THEN 'SILENT'
        WHEN MAX(expected_next_ts) < NOW() THEN 'OVERDUE'
        WHEN MAX(report_ts) < NOW() - INTERVAL '30 minutes' THEN 'STALE'
        ELSE 'OK'
    END AS staleness,
    (SELECT metrics FROM telemetry.system_reports sr2 
     WHERE sr2.system_name = sr.system_name ORDER BY report_ts DESC LIMIT 1) AS last_metrics
FROM telemetry.system_reports sr
GROUP BY system_name;
```

## Lyra Escalation

| Staleness | Action |
|-----------|--------|
| OK | Nothing |
| STALE (>30 min) | Light nudge, increment watch counter |
| OVERDUE (past expected) | Active investigation — A2A system/status query |
| SILENT (>2 hours) | Escalate: Telegram alert + SBOS task created |

When a system goes SILENT:
1. Lyra attempts A2A: `{"method": "system/status", "params": {}}`
2. If no response: check systemd, ping host
3. If still dead: create SBOS task, Telegram Brian
4. Document in agent_dreams for post-mortem
