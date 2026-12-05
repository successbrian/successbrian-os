# altair.distill_queue Schema (verified Aug 28, 2026)

Run `\\d altair.distill_queue` at the start of every session — schemas drift between sessions.

## Columns

| Column | Type | Nullable | Default | Notes |
|--------|------|----------|---------|-------|
| id | integer | NOT NULL | sequence | Primary key |
| distill_date | date | NOT NULL | CURRENT_DATE | Filter: `WHERE distill_date = CURRENT_DATE` |
| agent_name | text | NOT NULL | — | e.g. 'dealsdesk', 'vera' |
| current_soul_path | text | nullable | — | Full path to agent's SOUL.md |
| soul_line_count | integer | nullable | 0 | Lines in current SOUL.md |
| dream_count_24h | integer | nullable | 0 | Dreams in last 24h |
| kb_sent_count_24h | integer | nullable | 0 | KB messages sent by agent |
| kb_received_count_24h | integer | nullable | 0 | KB messages received by agent |
| dream_summary | text | nullable | — | Concatenated summary of 24h dreams (primary signal) |
| key_learnings | text[] | nullable | '{}' | Often a truncated fragment of dream_summary — treat as hint, not primary source |
| ecosystem_topics | text[] | nullable | '{}' | Often EMPTY. When present, contains KB/intel fragments with cross-agent value |
| needs_rewrite | boolean | nullable | false | TRUE = SOUL.md needs updating |
| rewrite_status | text | nullable | 'pending' | 'pending', 'in_progress', 'done', 'skipped' |
| processed_at | timestamptz | nullable | — | Set to NOW() on completion |
| created_at | timestamptz | nullable | now() | **This is the column name — NOT `queued_at`** |

## Common query patterns

### Today's agents needing rewrite
```sql
SELECT id, agent_name, current_soul_path, dream_summary, key_learnings, ecosystem_topics, created_at
FROM altair.distill_queue
WHERE distill_date = CURRENT_DATE AND needs_rewrite = true
ORDER BY created_at;
```

### Unprocessed backlog from prior days
```sql
SELECT distill_date, count(*) FROM altair.distill_queue
WHERE rewrite_status = 'pending'
GROUP BY 1 ORDER BY 1;
```

## Pitfalls

- **`queued_at` does NOT exist** — the digest prep script prose references `queued_at` but the actual column is `created_at`. Querying `queued_at` → `column "queued_at" does not exist`.
- **`processed_at` is NULL until you set it** — set it explicitly in the UPDATE.
- **`rewrite_status` CHECK constraint**: must be one of `pending`, `in_progress`, `done`, `skipped`.
- **`key_learnings` and `ecosystem_topics` are text[]** — they may be truncated to a single element. Always cross-check against `dream_summary` and `altair.agent_dreams` for full content.
