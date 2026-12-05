# PostgreSQL Schema Reference: deliberation_tasks Table

## Actual Column Definitions (from `information_schema.columns`)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, auto |
| session_id | integer | FK → deliberation_sessions |
| task_id | integer | Task number within session |
| topic | text | Task title |
| category | text | infrastructure/training/monetization/prospecting |
| priority | text | Optional |
| tags | text[] | **PostgreSQL array** — insert as `{tag1,tag2}` |
| agents_consulted | text[] | **PostgreSQL array** — insert as `{agent1,agent2}` |
| opinions | jsonb | **JSONB** — must be valid JSON with `true`/`false` booleans |
| consensus | boolean | `true`/`false`/`NULL` |
| resolution_status | text | pending/resolved/stagnant/superseded/deferred |
| resolved_at | timestamptz | |
| resolution_notes | text | |
| verification_notes | text | |
| last_reviewed | timestamptz | |
| stagnant_since | timestamptz | |
| hardware_context | jsonb | |
| created_at | timestamptz | default NOW() |

## Key Differences from Assumed Schema

| Assumed | Actual | Fix |
|---------|--------|-----|
| `agents` column | `agents_consulted` | Use correct column name |
| `result_json` column | `opinions` | Use `opinions` |
| JSON array for tags | `text[]` array | Use `{a,b}` literal |
| JSON array for agents | `text[]` array | Use `{a,b}` literal |
| Python `True`/`False` in JSON | JSON `true`/`false` | Use `json.dumps()` |

## Correct Insert Pattern (psycopg2)

```python
import json, psycopg2

conn = psycopg2.connect('postgresql://...')
cur = conn.cursor()

tags_str = '{' + ','.join(f'"{t}"' for t in tags) + '}'
agents_str = '{' + ','.join(f'"{a}"' for a in agents) + '}'
opinions_json = json.dumps(opinions_dict)  # ensures true/false not True/False

cur.execute('''
    INSERT INTO deliberation_tasks 
    (session_id, task_id, topic, category, tags, agents_consulted, opinions, consensus, resolution_status, hardware_context, created_at)
    VALUES (%s, %s, %s, %s, %s::text[], %s::text[], %s::jsonb, %s, %s, %s, NOW())
''', (session_id, task_id, topic, category, tags_str, agents_str, opinions_json, consensus, 'pending', '{}'))

conn.commit()
```

## Boolean Gotcha

```python
# WRONG - Python bool becomes "True"/"False" string in JSON
{'consensus': True}  # → "consensus": "True" (invalid JSON boolean)

# CORRECT - json.dumps converts to true/false
json.dumps({'consensus': True})  # → '{"consensus": true}'
```

## Session 8 Verification

```sql
SELECT task_id, topic, consensus, agents_consulted 
FROM deliberation_tasks 
WHERE session_id = 8 
ORDER BY task_id;
```

Returns 26 rows, 23 consensus=true, 3 consensus=false (tasks 2, 7, 21).