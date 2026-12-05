# SBOS Table Column Cheatsheet

Quick reference for the three most-inserted SBOS tables — verified column names.

## public.second_brain (altair DB)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, auto |
| topic | varchar | NOT `title` |
| category | varchar | |
| content | text | NOT `body`, NOT `summary` |
| confidence | varchar | 'high'/'medium'/'low' |
| source | varchar | NOT `sender` |
| verification | varchar | 'direct_query'|'web_search'|'brian_confirmed'|'cross_agent'|'inference' |
| confirmed_at | timestamp | |
| expires_at | timestamp | Default: now() + 30 days. NEVER > 90 days without Brian's approval |
| tags | text[] | PostgreSQL array literal: '{tag1,tag2}', NOT JSON |
| session_id | varchar | |
| created_at | timestamp | |
| access_count | integer | |

## public.knowledge_bridge (altair DB)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| target | text | 'altair'|'all'|agent name |
| source | text | NOT `sender` |
| message | text | |
| created_at | timestamp | |

## public.agent_dreams (altair DB)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| agent | text | NOT `name` |
| category | text | NOT `type` |
| title | text | |
| content | text | NOT `summary` |
| key_findings | jsonb | NOT `tags` — array of finding objects |
| metadata | jsonb | |
| created_at | timestamp | |

## Common Mistakes

- `public.second_brain`: using `title` instead of `topic`, `sender` instead of `source`
- `public.knowledge_bridge`: using `sender` instead of `source`
- `public.agent_dreams`: using `tags` instead of `key_findings`, `summary` instead of `content`
- PostgreSQL text[] columns: use '{a,b}' literal, NOT JSON ["a","b"]
- CTE RETURNING id with psql: use -q flag or capture first line only (avoids INSERT tag pollution)
