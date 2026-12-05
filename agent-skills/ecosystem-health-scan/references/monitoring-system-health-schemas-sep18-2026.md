# Monitoring System Health — Cross-DB Schemas (Sep 18 2026)

`monitoring_system_health` exists in BOTH `altair` and `ecosystem_central` with DIFFERENT schemas.

## altair database (STANDARD — use for cron jobs)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, auto-increment |
| check_name | varchar(100) | e.g. `pipeline_health_check_20260918_1648` |
| status | varchar(20) | `CRITICAL`, `WARNING`, `INFO`, `OK` |
| details | jsonb | Structured diagnostic data |
| checked_at | timestamp with time zone | When the check ran |

**INSERT template (altair):**
```sql
INSERT INTO monitoring_system_health (check_name, status, details, checked_at)
VALUES ('<check_name>', '<status>', '<jsonb_details>'::jsonb, NOW());
```

## ecosystem_central database (legacy)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| system_name | text | e.g. `altair_pipeline_health` |
| check_name | varchar(100) | Same check ID as altair |
| status | text | Severity |
| value | text | Summary string |
| threshold | text | Threshold definitions |
| message | text | Detailed message (long text) |
| checked_at | timestamp with time zone | When the check ran |

**⚠️ NEVER use ecosystem_central column names against the altair table** — `system_name`, `value`, `threshold`, `message` do NOT exist in altair. The altair table uses `details jsonb` instead.

## Quick check — which DB am I in?
```bash
# Check altair schema
psql -h /var/run/postgresql -U successbrian -d altair -c "\d monitoring_system_health"
# Check ecosystem_central schema
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "\d monitoring_system_health"
```

## Verified: Sep 18 2026 cron job uses altair schema.
