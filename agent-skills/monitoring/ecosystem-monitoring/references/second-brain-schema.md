# Second Brain INSERT Schema

## Table: altair.second_brain

```sql
INSERT INTO altair.second_brain 
  (topic, category, content, confidence, source, verification, 
   confirmed_at, expires_at, session_id, tags)
VALUES 
  ('topic-name','general','content text','high','direct_query','direct_query',
   NOW(), NOW()+INTERVAL '7 days','session-id','{tag1,tag2}');
```

## Required Columns
- `topic` — text, NOT NULL. The key insight or fact being captured.
- `category` — text, NOT NULL, default 'general'.
- `content` — text, NOT NULL. Full detail/explanation.
- `confidence` — text, NOT NULL, default 'high'. Values: high, medium, low.
- `source` — text. Where the info came from.
- `verification` — text, NOT NULL, default 'direct_query'. How it was verified.
- `confirmed_at` — timestamp with time zone, NOT NULL. When verified.
- `expires_at` — timestamp with time zone, NOT NULL. Should be NOW()+7d or sooner.
- `session_id` — text. The session where this was learned.
- `tags` — text[]. **PostgreSQL array literal**: `'{tag1,tag2,tag3}'` — NOT `'tag1,tag2'` (that throws malformed array literal error).

## Pitfalls to Avoid
1. **Tags must be curly-brace array**: `'{tag1,tag2}'` works, `'tag1,tag2'` fails.
2. **`content` cannot be NULL** — always provide content text.
3. **`expires_at` cannot be NULL** — always set `NOW()+INTERVAL '7 days'` or sooner.
4. **`confirmed_at` should be NOW()** when writing fresh knowledge.