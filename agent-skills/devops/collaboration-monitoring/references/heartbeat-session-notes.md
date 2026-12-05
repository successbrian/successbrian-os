# Heartbeat Alert Pattern - Session Updates

## June 27, 2026 Session Notes

### Training Status Source Correction
Training status comes from PostgreSQL `llm_trainer.altair.training_runs`, NOT local checkpoint files.
- **Database:** `llm_trainer` (not `leads_db`)
- **Table:** `altair.training_runs` with JSON `metrics` column
- **Query:** `SELECT (metrics->>'step')::int, (metrics->>'loss')::float, (metrics->>'epoch')::float, metrics->>'status' FROM altair.training_runs ORDER BY created_at DESC LIMIT 1`
- **Connection:** Use socket `/var/run/postgresql`, user `successbrian` (peer auth)

### Sensor Output Format
```
$ sensors | grep -E "(Tctl|edge)"
Tctl:         +93.4°C
edge:         +81.0°C
```

### Load Average
`uptime` shows load averages (1/5/15 min): `15:44:20 up 11 days, 23:42, 12 users, load average: 33.62, 34.25, 34.35`