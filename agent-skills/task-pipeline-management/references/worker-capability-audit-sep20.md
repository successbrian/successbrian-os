# Worker Capability Audit — Sep 20, 2026

## Summary
SBOS workers are **monitoring/maintenance loops**, NOT improvement workers. This distinction is critical for launch planning.

## Verification Data

### Database Evidence
```sql
-- Completed tasks with meaningful task_notes
SELECT COUNT(*) FROM successbrian_os.tasks
WHERE completed_at > NOW() - INTERVAL '24 hours'
AND task_notes IS NOT NULL AND task_notes != '[]';
-- Result: 2315

-- Completed tasks mentioning fix/deploy/commit/migration
SELECT COUNT(*) FROM successbrian_os.tasks
WHERE completed_at > NOW() - INTERVAL '24 hours'
AND (task_notes ILIKE '%fix%' OR task_notes ILIKE '%deploy%'
     OR task_notes ILIKE '%commit%' OR task_notes ILIKE '%migration%');
-- Result: 0
```

### Git Evidence
```bash
git -C /home/successbrian log --since="24 hours ago" --oneline | wc -l
git -C /home/agents/workspace log --since="24 hours ago" --oneline | wc -l
# Result: 0 commits on both repos in 24h
```

### System Operations Log Sample (last 6h)
```
vendor_discovery / SCAN_CYCLE_COMPLETE / OK / {'message': 'Vendor discovery pipeline complete: 6 steps, 2 alerts'}
arbitrage_engine / FIND_COMPLETE / OK / {'message': 'Found 0 potential arbitrage opportunities in 7 days'}
purchase_workflow / PURCHASE_PROCESS_ERROR / ERROR / {'message': "operator does not exist: uuid = integer..."}
```

## What Workers Actually Do
1. **Service health checks** — loop every 30s, check service status
2. **Vendor discovery** — cron-based pipeline scans
3. **Arbitrage detection** — cross-channel comparison (currently 0 opportunities)
4. **Monitoring tasks** — research, metrics collection, periodic checks

## What Workers DON'T Do
- **Write code** — no commits, no code changes
- **Fix bugs** — errors logged but not resolved
- **Deploy anything** — no deployments observed
- **Push commits** — git history silent
- **Improve the OS** — structural changes require manual intervention

## Implications for Launch Goals

### Problem
Launch goals #2148-#2157 require **builder work**:
- Code development (muncheye launch jacking scripts)
- Deployment (TrafficStreemz infrastructure)
- Configuration (MLM platform setup)

### Current Reality
Workers can handle **monitoring tasks**:
- Check if service is running
- Log health status
- Send alerts

But they cannot:
- Install packages
- Write Python scripts
- Configure databases
- Execute deployment workflows

### Solutions
1. **Dedicated builder worker** — Create a new worker type with coding/deployment capabilities
2. **Manual execution** — Altair directly executes builder tasks
3. **Task delegation** — Break builder tasks into smaller chunks that monitoring workers can handle (verification, polling, etc.)

## Verification Checklist

When assessing whether a worker is actually improving the system vs. just monitoring:

- [ ] Query tasks for code-related keywords (fix, deploy, commit, migration)
- [ ] Check git history for commits in last N hours
- [ ] Review system_operations_log for actual changes vs. just observations
- [ ] Verify binaries/scripts exist that weren't there before
- [ ] Check file modification timestamps
- [ ] Compare database schema before/after worker runs

## Test Pattern

The 10-point verification script confirmed:
1. ✅ Dual-write to both tables
2. ✅ Schema alignment
3. ✅ Status convention correct (pending→canonical, backlog→live)
4. ✅ Independent ID spaces maintained
5. ✅ Worker field validated
6. ✅ Python compile passes
7. ✅ Probe task routing correct
8. ✅ Dispatcher query matches status
9. ✅ Actual pickup observed (Task 589 claimed)
10. ✅ All consumers aligned

**But**: Points 1-8 verify **task routing**, not **worker capability**. Point 9 verifies one task was picked up, but that task was a **research task** (checking vendor data), not a **builder task** (fixing code).