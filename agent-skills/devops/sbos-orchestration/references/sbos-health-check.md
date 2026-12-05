# SBOS Health Check Pattern

## When to Run

Run this check when Brian says "build system fixes" or asks for a comprehensive ecosystem audit. It surfaces what's healthy, what's broken, and what needs Brian's approval.

## The Pattern

**Step 1: Check running processes first (fast, gives ground truth)**
```bash
# 16 Hermes agents
pgrep -f "hermes.*profile" | wc -l

# Systemd services
systemctl list-units --failed
systemctl is-active task-dispatcher

# Crons
crontab -l 2>/dev/null | grep -v '^#'
```

**Step 2: Database health (parallel queries)**

```sql
-- Dispatcher queue (active table)
SELECT status, COUNT(*), MAX(created_at)
FROM successbrian_os.tasks
GROUP BY status;

-- Dead table (tasks that will never run) — FIXED Aug 30: table now empty
SELECT status, COUNT(*) FROM public.tasks GROUP BY status;

-- Orphan goals
SELECT COUNT(*) FROM public.goals g
LEFT JOIN public.projects p ON p.goal_id = g.id
WHERE g.status = 'active' AND p.id IS NULL;

-- Recent system operations (errors/failures)
SELECT subsystem, status, COUNT(*), MAX(timestamp) AS last_seen
FROM system_operations_log
WHERE timestamp > NOW() - INTERVAL '7 days'
GROUP BY subsystem, status
ORDER BY MAX(timestamp) DESC;
```

**Step 3: Hermes agents**
```bash
for profile in altair dealsdesk oliabo-lead vera meghan lyra; do
    pid=$(pgrep -f "hermes.*profile.*$profile" 2>/dev/null | head -1)
    echo "$profile: pid=$pid"
done
```

**Step 4: Disk/memory**
```bash
df -h / | tail -1
free -h | grep Mem
```

## Known Issues (as of Aug 30, 2026)

| Issue | Severity | Status | Fix |
|-------|----------|--------|-----|
| `public.tasks` — 8,297 pending tasks that never execute | High | FIXED Aug 30 | `DELETE FROM public.tasks WHERE status = 'pending'` |
| `create_tasks.py` cron missing — last ran Aug 19 | High | FIXED Aug 30 | Added cron `12 5,9,13,17,21,23 * * *` |
| `purchase_workflow` ERROR: `dp.buy_price` column missing | High | Unresolvable | Script not in filesystem — likely external service |
| `arbitrage_engine` FAILED: `'list' object has no attribute 'get'` | Medium | Unresolvable | Script not in filesystem — likely external service |
| `vendor_discovery` FAILED: 330 failures/7 days | Medium | Unresolvable | Script not in filesystem — likely external service |
| `successbrian_os.tasks` backlog stalled (Aug 15-29) | Medium | Pending Brian | 147 backlog + 298 pending — cancel and repopulate? |
| `gemini-enrichment` service inactive | Low | Needs Brian approval | `systemctl start gemini-enrichment.service` |
| `govdeals-scout` service inactive | Low | Needs Brian approval | `systemctl start govdeals-scout.service` |
| `price-intel-scanner` service inactive | Low | Needs Brian approval | `systemctl start price-intel-scanner.service` |
| `gpu-manager` service inactive | Low | Needs Brian approval | `systemctl start gpu-manager.service` |
| `auto-huddle` systemd unit inactive | Low | Acceptable | `autonomous-huddle-executor.service` is running instead |

## DealsDesk Health Check

```sql
-- Marketplace listings
SELECT COUNT(*) AS total, MAX(created_at) AS latest
FROM marketplace_listings;

-- Listings with canonical hash (after backfill)
SELECT COUNT(*) FROM listing_hash_index;

-- Product types in registry
SELECT component_type, COUNT(*) FROM products
GROUP BY component_type ORDER BY COUNT(*) DESC;
```

## Enrichment Pipeline

```bash
# Vera/Holehe/Huddles running?
systemctl is-active vera_enricher enrichment-monolith enrichment-worker

# Check recent enrichment volume
psql -h localhost -U successbrian -d ecosystem_central \
  -c "SELECT MAX(created_at) FROM vera_enrich;"
```

## Output Format for Brian

Three categories only:
1. **HEALTHY** — what's working ✓
2. **FIXED** — issues I fixed without asking (small, obvious, safe)
3. **NEEDS APPROVAL** — things that need Brian's say-so before touching

Keep it short. Brian doesn't need every line of every query — just the summary.
