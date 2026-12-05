# Duplicate Root-Cause Diagnosis

When a queue/outbox floods with duplicates, DON'T just dedup — find WHY. Group by content hash first, then read the pattern in timestamps and delivery state. The pattern identifies the bug class.

## Step 1 — Group by content hash (find WHAT duplicates)

```sql
SELECT agent, md5(message_text) AS content_hash, COUNT(*) AS copies,
       MIN(created_at) AS first_seen, MAX(created_at) AS last_seen,
       MAX(created_at) - MIN(created_at) AS span
FROM successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY agent, md5(message_text)
HAVING COUNT(*) > 1
ORDER BY copies DESC;
```

## Step 2 — Read `span` to classify the bug type

Two distinct patterns, two different bugs:

| Span | Pattern | Root cause class |
|------|---------|------------------|
| seconds to ~2 min | rapid-fire | heartbeat/cycle double-write (same event emitted 2-3x) |
| hours (e.g. 18h) | re-insertion loop | cooldown/dedup guard not respecting itself; same alert re-emitted every 1-2h |

Rapid-fire duplicates = a producer writing N times per event. Re-insertion loops = a feedback loop: an escalate/alert path that should fire once per cooldown window but fires every cycle.

## Step 3 — Inspect delivery state per duplicate

`telegram_message_id` reveals the delivery pipeline:

- `NULL` → not yet claimed by the bridge
- `-1` → marked "queued" by `pg_to_redis_outbox_bridge`
- positive int → actually delivered to Telegram

If every duplicate has BOTH a `-1` row AND a positive row, the delivery path is doing **INSERT-not-UPDATE**: `record_sent()` inserts a NEW row with the real `telegram_message_id` instead of updating the queued row. Net effect = 2 outbox rows per delivered message. Fix: change `record_sent` to `UPDATE ... WHERE id = <queued_id>`.

## Step 4 — Verify the finding against live state (don't trust the alert)

A monitoring agent can re-broadcast a stale "STUCK/DEAD" signal indefinitely. Before acting on a repeated alert, check ground truth:

```sql
-- Is the "stuck" worker actually alive?
SELECT worker_name, status, last_heartbeat, NOW() - last_heartbeat AS ago
FROM delegation_workers ORDER BY last_heartbeat DESC;

-- Does the "huge backlog" actually exist?
SELECT worker_type, status, COUNT(*) FROM tasks
GROUP BY worker_type, status ORDER BY COUNT(*) DESC;
```

Real-world case (2026-09-02): `sbos-watcher` re-broadcast "meghan-fixer-1 STUCK with ~1190 pending tasks" 285x/day for 50 days straight. Truth: last heartbeat 50 days ago (dead), tasks table showed 2516 completed / 0 pending (no backlog). The "STUCK" signal was a stale ghost. Fix = mark worker offline + make the watcher report a stuck worker ONCE, not every cycle.

## Step 5 — Track duplicates so fixes are provable

`public.dedup_log` (ecosystem_central) records each duplicate group with a root cause, so you can (a) see why it duplicated, (b) confirm a fix stopped growth (`resolved=true` when copy_count stops climbing), (c) catch new patterns early.

```sql
CREATE TABLE IF NOT EXISTS public.dedup_log (
    id BIGSERIAL PRIMARY KEY,
    content_hash TEXT NOT NULL,
    agent TEXT NOT NULL,
    first_seen TIMESTAMPTZ DEFAULT NOW(),
    last_seen TIMESTAMPTZ DEFAULT NOW(),
    copy_count INTEGER DEFAULT 1,
    root_cause TEXT,
    resolution TEXT,
    resolved BOOLEAN DEFAULT false,
    resolved_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_dedup_hash ON public.dedup_log(content_hash);
CREATE INDEX IF NOT EXISTS idx_dedup_agent ON public.dedup_log(agent, resolved);
```

## Verified root causes (2026-09-02, SuccessBrian OS)

1. **Meghan heartbeat double-write** — 2-3x per cycle. Fix: idle filter (`is_real_decision`) + Redis seen-set dedup.
2. **`escalate_to_brian()` feedback loop** — 6h cooldown not respected, re-inserts every 1-2h (10x dup over 18h). Fix: mark alert `escalated=true` after first push.
3. **`record_sent()` INSERT-not-UPDATE** — 2 rows per delivered message.
4. **Hourly threshold misconfig** — `personal_signups_hourly` threshold 0.0416 (= monthly goal ÷ 720h) fires every single hour. Hourly metrics should never use a monthly-derived threshold; keep daily/monthly only.
