# Session Search Recovery (Migration)

When a previous migration attempt was interrupted and the cursor file is lost, use `session_search` to reconstruct what happened.

## What session_search can recover

- **Cursor position** — the last processed batch's cursor value appears in log output
- **Error details** — why DELETE timed out, which permissions failed, batch size that worked
- **Total migrated** — final count from the log
- **Script contents** — the exact version of the migration script that was running
- **Remaining records count** — what was left when the process died
- **Name regex pattern used** — critical for knowing which records the filter caught

## How to search

```python
# Find sessions about the migration
session_search(query="migrate_all database consolidation oliabo_leads", limit=5)

# The result includes:
# - bookend_start: first messages with setup (kickoff)
# - messages: ±5 messages around the match with the anchor flagged
# - bookend_end: last messages with decisions (resolution)
```

Each result carries `bookend_start` (first 3 messages — the goal) and `bookend_end` (last 3 messages — the resolution/decisions made). Scroll with:

```python
session_search(session_id="...", around_message_id=12345, window=10)
```

## Context compacted sessions

When a session gets long, Hermes compacts it. The compaction summary includes an "Active State" section with:
- Running PIDs and their cursors
- Database connections in use
- Status of each component
- Relevant file paths

This is often the most useful part — it tells you exactly what was running and where.

## Signals that recovery is needed

1. No cursor file at `/tmp/migration_cursor.txt`
2. Old DB still has records with same status (e.g., `status='enriched'`)
3. No tracking table in target DB
4. Previous log ends with `DELETE timed out` or `permission denied`
5. Records exist in both old and new DB (duplicate possibility)
