# MSV Task Queue Optimization — Cron Pattern Applied (Sep 2026)

The MSV task queue optimization (Sep 2026) applies the cron pattern directly by replacing a broken multi-tenant queue (`people.tasks`) with a dedicated 3-layer system managed by systemd timers:

| Component | Cron/Timer | Purpose |
|-----------|------------|---------|
| **Feeder** | `OnCalendar=*:0/2:00` (every 2 hours) | Fill `msv_task_queue` to 2,750 records from source tables |
| **Collector** | `OnCalendar=*:0/5` (every 5 minutes) | Process completed tasks, write to `people.people`, archive |
| **Maintenance** | `OnCalendar=*-*-* 03:00:00` (daily) | Cleanup archives, run ANALYZE |
| **Workers** | `Restart=always` (systemd) | 4 persistent workers claiming from fast queue |

**Result**: Eliminated the two-layer bug pattern for MSV:
- **Layer 1 (scheduler)**: Systemd timers replaced unreliable cron dispatch
- **Layer 2 (job logic)**: Fast claim query (2ms) replaced broken slow query (15s)
- **Verification**: `journalctl -u msv-task-queue-feeder -f` shows consistent 2-hour runs; claim performance verified via `EXPLAIN ANALYZE`

**Reference**: `references/msv-task-queue-optimization-2026-09-05.md` — Complete implementation details

---

This pattern demonstrates: when a cron-based queue system is fundamentally broken (slow queries, wrong tables, no recovery), the fix is NOT "tune the cron" but **replace with a dedicated, fast queue managed by reliable timers**.