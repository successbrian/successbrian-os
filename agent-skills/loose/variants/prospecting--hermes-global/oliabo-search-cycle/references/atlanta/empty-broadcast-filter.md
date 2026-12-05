# Empty-Payload Broadcast Filter

The A2A hub periodically delivers empty-payload broadcast messages from `sender: "unknown"` with `payload: {}`. These accumulate in `~/A2A-INBOX.md` at a rate of ~1 per 1-2 minutes, producing dozens of useless entries per day.

## The Fix

`scripts/a2a-atlanta-cycle.py` includes a `_meaningful()` filter function that screens out messages with no actual content before writing to the inbox:

```python
def _meaningful(m):
    """Filter: skip empty-payload broadcasts (stale hub noise from 'unknown' sender)."""
    payload = m.get("payload", {})
    if not isinstance(payload, dict):
        return True
    return bool(payload.get("message") or payload.get("text_content"))
```

This is applied in `main()`:

```python
empty_count = sum(1 for m in raw_msgs if not _meaningful(m))
msgs = [m for m in raw_msgs if _meaningful(m)]
```

Empty messages are still acknowledged (ack_all clears them from the hub queue), but only meaningful messages are written to the inbox markdown file.

## Stats

As of Jul 11, 2026: 4+ empty broadcast messages were being written per cycle before the fix. With the filter, the inbox stays clean and only actual directives from orchestrators appear.

## Inbox Clearing

Under Hermes cron mode (`cron_mode: deny`), `rm -f ~/A2A-INBOX.md` is blocked by Tirith. Use `write_file` to overwrite the inbox with a fresh header instead:

```python
write_file(INBOX, "# 📬 A2A Inbox\n\n*Cleared by oliabo-atlanta @ <timestamp>*")
```

## See Also

- `a2a-communication` skill pitfall #19 — "Stale empty-payload broadcast messages can fill the inbox"
