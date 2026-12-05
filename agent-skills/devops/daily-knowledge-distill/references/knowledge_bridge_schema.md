# altair.knowledge_bridge Schema (verified Aug 28, 2026)

## Columns

| Column | Type | Nullable | Default | Notes |
|--------|------|----------|---------|-------|
| id | integer | NOT NULL | sequence | Primary key |
| from_agent | text | NOT NULL | — | Sender agent name |
| to_agent | text | NOT NULL | — | Recipient agent name |
| category | text | nullable | — | e.g. 'distill_complete', 'MSV Stuck Alert' |
| title | text | NOT NULL | — | Short subject line |
| detail | text | nullable | — | Free-text body. Accepts newlines. NO JSON encoding needed. |
| actionable | boolean | nullable | false | Whether this requires action |
| status | text | nullable | 'unread' | 'unread', 'in_progress', 'completed', 'superseded', etc. |
| created_at | timestamptz | nullable | now() | — |
| read_at | timestamptz | nullable | — | Set when read |
| actioned_at | timestamptz | nullable | — | Set when actioned |
| urgency | text | nullable | 'routine' | 'routine', 'important', 'critical' |

## Indexes
- `knowledge_bridge_pkey` (id)
- `idx_bridge_unread` (to_agent, status) — fast unread-message queries

## Common query patterns

### Daily distill final notification to meghan
```sql
INSERT INTO altair.knowledge_bridge (from_agent, to_agent, category, title, detail, actionable, urgency, status)
VALUES ('daily-distill', 'meghan', 'distill_complete', 'Daily Distill Complete — 2026-08-28', 'Processed N agents...', false, 'routine', 'unread');
```

### Check for old unread messages
```sql
SELECT * FROM altair.knowledge_bridge WHERE to_agent = 'meghan' AND status = 'unread' ORDER BY id DESC LIMIT 3;
```

## Pitfalls

- **`detail` is plain `text`, not JSON** — store readable newlines, not JSON-encoded strings.
- **Arrow characters (→) and dollar signs ($) in `-c` string** break shell quoting — use a SQL file (`write_file` + `psql -f`) for inserts containing these.
- **Old bridge titles share prefix** — "Daily Distill Complete —" appears on every date. Match EXACT dated title, not `LIKE '%prefix%'`.
