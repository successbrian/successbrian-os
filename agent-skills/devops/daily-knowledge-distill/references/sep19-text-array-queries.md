# Sep 19 Text[] Array Query Patterns

Confirmed on 2026-09-19 that `distill_queue.key_learnings` and `distill_queue.ecosystem_topics` are `text[]` (NOT jsonb).

## Querying text[] fields

```sql
-- Access first element
SELECT key_learnings[1] FROM altair.distill_queue WHERE agent_name = 'oliabo-lead';

-- Get array length
SELECT array_length(key_learnings, 1) FROM altair.distill_queue WHERE agent_name = 'oliabo-lead';

-- Check if empty (returns 0 for empty arrays, NOT NULL)
SELECT array_length(key_learnings, 1) FROM ...;
-- If NULL → column itself is NULL (not just empty). If 0 → empty array.

-- Check content presence
SELECT 'has_data' WHERE array_length(key_learnings, 1) > 0;
```

## Key discovery: DB fields empty ≠ no learnings

On Sep 19, both queued agents had `key_learnings = {}` and `ecosystem_topics = {}` in the DB. But the prep digest and knowledge_bridge had rich content. Always cross-reference:
1. Prep digest agent details
2. `altair.knowledge_bridge` messages for that agent
3. `altair.agent_dreams` entries

## Inserting with text[] columns

```sql
INSERT INTO altair.ecosystem_knowledge (..., keywords, linked_agents)
VALUES ('2026-09-19', 'vera', ...,
        ARRAY['STALE','heartbeat','A2A']::text[],
        ARRAY['altair','meghan']::text[]);

-- Empty arrays need explicit cast:
ARRAY[]::text[]
-- NOT: ARRAY[]  ← fails with "cannot determine type of empty array"
```

## Verified: heredoc INSERT works

`terminal()` with `sudo -u successbrian psql -d llm_trainer <<'EOSQL'` works for multi-row INSERTs (11 rows on Sep 19). The heredoc pitfall from Sep 18 may be context-dependent. Use `write_file` + `psql -f` for complex SQL with special characters; heredoc is fine for straightforward multi-row INSERTs.
