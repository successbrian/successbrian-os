# Redis Queue Inspection — MSV Pipeline Health

## Connection Details

```python
import redis
r = redis.Redis(
    host='100.118.196.66',  # A2A hub / node zero
    port=6379,
    password='mavity-pipeline-2026',
    decode_responses=True
)
```

## Queue Status

```python
pending    = r.llen('msv:pending')     # names waiting for scraping
processing = r.llen('msv:processing')   # names being scraped right now
complete   = r.llen('msv:complete')     # names finished
failed     = r.llen('msv:failed')       # names that errored out
```

## Peek at the Front of the Queue

```python
if pending > 0:
    sample = r.lrange('msv:pending', 0, 3)
    for item in sample:
        print(f"  Next: {item[:200]}")
```

The first items in the queue should have `"state":"MN"` since the feeder prioritizes MN first.

## Interpreting Results

| State | Meaning |
|-------|---------|
| `pending > 500K` | Queue is full. MSV is not consuming (Gamma offline or rate-limited) |
| `processing > 0` | Scrapers are actively working |
| `complete > pending` | MSV is processing faster than the feeder adds |
| All zero | Everything processed OR nothing running. Check scrapers. |

## When Gamma Is Offline

The queue fills up but nothing consumes it. The local `msv_scraper.py` instances on k11-alpha lack fresh AWS IPs and get rate-limited. Push MN names to `people_discovery` directly as a parallel path.

## Warning

The `msv:complete` list may show 0 even though the `oliabo_leads` table has enriched records. The complete queue may be flushed or a different tracking mechanism. Cross-reference with the `emails` table and `oliabo_leads.msv_status` to confirm enrichment is actually happening.
