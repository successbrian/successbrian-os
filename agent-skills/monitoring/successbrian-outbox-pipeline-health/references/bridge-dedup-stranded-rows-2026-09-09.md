# Bridge Dedup Stranded Rows — 2026-09-09

## Symptom

`successbrian_outbox` had 4 rows with `telegram_message_id IS NULL` (agent=`meghan`, created 2026-09-09 20:00 CDT). Delivery was otherwise 99.2% (1685/1698 in 24h). The `pg_to_redis_outbox_bridge.py` process was running (PID 26826, 11h uptime) but not processing them.

## Root cause

The bridge's content-hash dedup set (`pg2redis:seen_hashes` in Redis) already contained the hashes for all 4 rows. The bridge's `fetch_undelivered()` query returns rows where `telegram_message_id IS NULL`, but the main loop skips any row whose hash is already in `seen_hashes`:

```python
if content_hash in seen_hashes:
    LOG.info("Skipping duplicate from %s: %s (hash=%s)", source, ...)
    continue
```

This is correct for genuinely duplicate messages, but a bridge crash after `r.lpush()` succeeded and before `mark_delivered()` ran leaves the hash in Redis with the PG row still NULL. On restart, the bridge skips the row forever.

## Fix applied

Patched `/home/successbrian/scripts/pg_to_redis_outbox_bridge.py`:

```python
if content_hash in seen_hashes:
    # A prior crash can leave the Redis dedup hash behind while
    # the PG row is still NULL. Retry the row instead of
    # stranding it forever; a failed LPUSH remains retryable.
    seen_hashes.remove(content_hash)
    new_hashes.add(content_hash)
    LOG.info("Retrying stranded outbox row from %s: %s (hash=%s)", ...)
```

Then killed the old bridge (PID 26826) and restarted it. The restarted bridge reprocessed all 4 rows — 2 already delivered (telegram_message_id 150803/150802), 2 queued (-1).

## Verification

Ran a verification script that:
1. Fetched the 4 rows from PG
2. Checked their hashes against `pg2redis:seen_hashes`
3. Applied the new retry logic
4. Asserted all 4 rows would be retried (not skipped)
5. Confirmed Redis queue length drained to 0 (successbrian-svc consuming)

Result: all 4 rows retried, assertions passed, queue empty.

## Detection pattern

To find stranded rows in future health checks:

```sql
SELECT id, agent, created_at, telegram_message_id
FROM public.successbrian_outbox
WHERE telegram_message_id IS NULL
  AND created_at < now() - interval '10 minutes'
ORDER BY created_at;
```

If rows appear here and the bridge is running, check `redis-cli smembers pg2redis:seen_hashes` and compare hashes. If the hash is present, the bridge is skipping them — apply the retry fix.

## Related

- `successbrian-outbox-pipeline-health` — the parent skill, updated with this as cause #4
- `pg_to_redis_outbox_bridge.py` — the patched script