# ecosystem_central altair Schema — Quick Reference

Verified column layouts for `ecosystem_central` → `altair` schema tables, queried during enrichment monitoring and session continuity checks.

**DB**: `ecosystem_central`
**Schema**: `altair`
**Connection**: `sudo -u postgres psql -d ecosystem_central`

## second_brain

Verified facts, lessons, learnings. Tags, expiry, confidence, verification status.

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK, nextval |
| topic | text | e.g. "Vera Gemini Worker", "Enrichment Service Monitor" |
| category | text | default `'general'` |
| content | text | the actual entry |
| confidence | text | default `'high'` |
| source | text | |
| verification | text | default `'direct_query'` |
| confirmed_at | timestamptz | |
| expires_at | timestamptz | MUST be ≤ 90 days without Brian's approval |
| session_id | text | |
| tags | text[] | |
| created_at | timestamptz | |
| updated_at | timestamptz | |

**Sample query** (most recent entries):
```sql
SELECT topic, category, content, expires_at, confidence
FROM altair.second_brain
ORDER BY created_at DESC LIMIT 3;
```

## recheck_registry

Items due for re-verification on a cadence (default 14 days).

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| subject | text | NOT NULL — NOT `title` |
| content | text | |
| category | text | e.g. `'recovered-signal'` |
| source | text | |
| cadence_days | integer | default 14 |
| cadence_label | text | default `'14d'` |
| last_verified_at | timestamptz | |
| status | text | default `'active'` |
| verified_by | text | default `'brian'` |
| note | text | |
| created_at | timestamptz | |

**Due today**: `SELECT subject, category, status, last_verified_at FROM altair.recheck_registry WHERE status = 'active' ORDER BY last_verified_at DESC NULLS LAST LIMIT 5;`

## question_engine

Brian's unanswered questions. NOT a status column — check `answered_at IS NULL`.

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| asker | text | e.g. `'oliabo-lead'`, `'brian'` |
| target | text | e.g. `'gemini'`, `'brian'` |
| question | text | NOT NULL |
| answered_at | timestamptz | NULL = unanswered |
| answer | text | |
| created_at | timestamptz | |

**Open questions**: `SELECT asker, target, question, answered_at FROM altair.question_engine WHERE answered_at IS NULL LIMIT 5;`

## knowledge_bridge

Cross-agent messages. Check after running any monitor for alerts from other agents.

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| sender | text | default `'meghan'` |
| target | text | e.g. `'altair'`, `'all'` |
| subject | text | NOT NULL |
| body | text | NOT NULL — NOT `message` |
| urgency | text | check constraint: `'routine'`/`'important'`/`'critical'` |
| created_at | timestamptz | |
| read_at | timestamptz | |

**Recent alerts**: `SELECT sender, target, subject, urgency, body FROM altair.knowledge_bridge WHERE target IN ('altair','all') ORDER BY created_at DESC LIMIT 5;`

## agent_dreams

Agent session dreams (NOT `title`/`content` columns).

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| agent_name | text | NOT NULL |
| dream_type | text | e.g. `'session'` |
| summary | text | NOT NULL — NOT `title` |
| details | text | |
| metrics | jsonb | |
| created_at | timestamptz | |

**Insert template**:
```sql
INSERT INTO altair.agent_dreams (agent_name, dream_type, summary, details, metrics)
VALUES ('altair', 'session', 'short summary', 'longer details', '{"key":"value"}');
```

---

**Key lesson (Sep 15 2026)**: Guessing column names for these 5 tables cost 3+ failed query rounds. Always run `\d altair.tablename` on `ecosystem_central` before writing queries. This file documents the verified layouts.
