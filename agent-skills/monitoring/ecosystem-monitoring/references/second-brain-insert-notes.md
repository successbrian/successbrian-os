# Second Brain INSERT Notes

When writing to `altair.second_brain` from monitoring/analysis scripts, all these columns are required (NOT NULL constraint enforced):

```sql
INSERT INTO altair.second_brain (
  topic,          -- short kebab-case slug, e.g. 'ecosystem-:30-analysis'
  category,       -- e.g. 'general', 'incident', 'learning', 'decision'
  content,        -- the finding/lesson text
  confidence,     -- 'high' (≥0.85) or 'medium' (0.70-0.84)
  source,         -- e.g. 'cron-:30-analysis', 'direct_query', 'session-abc123'
  verification,   -- typically 'direct_query' for DB-sourced entries
  expires_at,     -- NOW() + interval (max 90 days without Brian's approval)
  tags            -- array, e.g. '{altair,ecosystem,analysis}'
) VALUES (...);
```

Common mistake: omitting `topic`, `confidence`, `expires_at`, or `verification` causes NOT NULL constraint errors. Always include all required columns explicitly.

Confidence levels:
- `high` — verified by direct query or multiple sources (≥0.85)
- `medium` — strong signal but not fully verified (0.70-0.84)
- `low` — unverified observation (<0.70)

Expires rule: Default to NOW() + 7 days for analysis entries, NOW() + 3 days for incident entries. Never exceed 90 days without Brian's approval.
