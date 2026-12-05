# production_alerts Schema Reference (Cron Verification)

Table: `ecosystem_central.public.production_alerts`

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK, nextval |
| pipeline_name | text | e.g. `revenue`, `oliabo_leads`, `vera_enricher`, `email_engagement` |
| metric_name | text | e.g. `revenue_hour`, `leads_produced_hour`, `vera_throughput` |
| current_value | numeric | Observed value at trigger time |
| threshold_value | numeric | The target/threshold that was missed |
| direction | text | Alert direction |
| **severity** | text | **`warning` or `critical`** — NOT `alert_severity` |
| message | text | Human-readable alert text |
| suggested_action | text | Suggested fix (nullable) |
| goal_id | integer | Links to production_targets (nullable) |
| triggered_at | timestamptz | When the alert fired |
| acknowledged | boolean | False until production_reactions.py or cron acknowledges |
| acknowledged_at | timestamptz | When acknowledged (nullable) |
| resolved | boolean | False until the underlying issue is fixed |
| resolved_at | timestamptz | When resolved (nullable) |

### Key indexes
- `idx_pa_pipeline` on `(pipeline_name, triggered_at DESC)`
- `idx_pa_unacked` on `(acknowledged, resolved, severity, triggered_at DESC)`

### Common cron verification queries

**New alerts since last run:**
```sql
SELECT pipeline_name, metric_name, severity, triggered_at
FROM production_alerts
WHERE triggered_at >= '<last_run_time>'
ORDER BY triggered_at;
```

**Existing unacknowledged rows (block dedup):**
```sql
SELECT pipeline_name, metric_name
FROM production_alerts
WHERE acknowledged=false AND resolved=false;
```

**Dedup check — is this (pipeline, metric) already tracked unacknowledged?**
```sql
SELECT count(*) FROM production_alerts
WHERE pipeline_name='<name>' AND metric_name='<name>'
  AND acknowledged=false AND resolved=false;
```