# Production Monitoring — DB Routing & Alert Verification

## Database Routing

Production tracking tables live in the **ecosystem_central** database, NOT the `altair` database.

```bash
# Correct connection for production tracking tables
psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central

# WRONG — production_* tables do not exist in altair
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair
```

### Key Tables (ecosystem_central.public)
| Table | Purpose |
|-------|---------|
| `production_hourly` | Per-hour metric snapshots |
| `production_daily` | Daily rollups with trends |
| `production_targets` | Metric definitions, targets, goal wiring |
| `production_alerts` | Threshold breach alerts |

### Running the Tracker
```bash
cd /home/agents/workspace/scripts && python3 production_tracker.py
python3 production_tracker.py --daily  # force daily rollup
```

### Checking for NEW Alerts After a Run
Compare `(pipeline_name, metric_name)` with `acknowledged=false AND resolved=false` BEFORE and AFTER the run. Report only CRITICAL ones that are genuinely new.

## Revenue Source Hierarchy
`velocity_events` is a stale test fixture (last write: Jul 2026). Revenue uses live sinks:
1. `flip_sales.sale_price WHERE sold_at > NOW() - INTERVAL '1 hour'`
2. `sales_orders.total WHERE payment_status ILIKE '%paid%' AND created_at > NOW() - INTERVAL '1 hour'`
3. `content_revenue.amount WHERE received_at > NOW() - INTERVAL '1 hour'`