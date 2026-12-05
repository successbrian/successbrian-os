# Escalation Write-Back Table Schemas (ecosystem_central)

These are the ACTUAL column names for the three escalation write-back targets. The Complete FAIL Escalation Protocol in the main skill references these tables but does not specify exact schemas. Use these to avoid INSERT failures.

---

## 1. public.second_brain

```sql
INSERT INTO public.second_brain (
    topic, category, content, confidence, source, verification, expires_at, tags, session_id
) VALUES (
    'SBOS Harness FAIL + Stagnation Escalation (2026-09-18)',
    'sbos-health',
    'Full diagnostic text here...',
    'high',
    'harness-automation',
    'live-db-verified',
    NOW() + INTERVAL '14 days',
    ARRAY['harness', 'sbos-health', 'stagnation'],  -- text[] array, NOT string
    'harness-fail-20260918-0814'
);
```

**Key columns:**
- `topic` (text) — NOT `title`
- `category` (text)
- `content` (text) — NOT `note` or `body`
- `confidence` (text) — 'high'/'medium'/'low'
- `source` (text)
- `verification` (text)
- `expires_at` (timestamp) — default 90 days max, 14 days for escalation
- `tags` (text[]) — PostgreSQL array literal `ARRAY['tag1', 'tag2']`, NOT comma-separated string
- `session_id` (text) — for traceability

---

## 2. public.knowledge_bridge

```sql
INSERT INTO public.knowledge_bridge (
    source_agent, target_agent, message, urgency, created_at
) VALUES (
    'altair',
    'all',  -- target_agent accepts 'all' as literal string
    '{"escalation":"SBOS Harness Complete FAIL State","summary":"...","top_stale_tasks":[...]}',
    'high',
    NOW()
);
```

**Key columns:**
- `source_agent` (varchar) — NOT `source`
- `target_agent` (varchar) — NOT `target`
- `message` (text) — JSON string payload
- `urgency` (varchar) — 'low'/'normal'/'high'/'critical'
- `created_at` (timestamp) — auto-set to NOW()

**NO tags column exists** — include tags inside the JSON `message` payload if needed.

---

## 3. public.agent_dreams

```sql
INSERT INTO public.agent_dreams (
    agent, category, training_topic, title, content, key_findings, metadata, created_at
) VALUES (
    'altair',
    'sbos-health',
    'harness-fail-20260918-0814',
    'SBOS Harness Complete FAIL - Escalation Written',
    'Harness run at 2026-09-18 08:14 CDT: SBOS health=FAIL...',
    'Stagnation confirmed: 32+ stale critical tasks, all revenue gates dead...',
    '{"run_time":"2026-09-18T08:14:46","stale_critical":36,"actions_taken":0}',
    NOW()
);
```

**Key columns:**
- `agent` (varchar) — NOT `session_id`
- `category` (varchar)
- `training_topic` (varchar) — session identifier goes here
- `title` (varchar)
- `content` (text)
- `key_findings` (text)
- `metadata` (jsonb) — structured data for programmatic access
- `created_at` (timestamp) — auto-set to NOW()

**NO `session_id` column** — use `training_topic` for session identifier.
**NO `dream_data` column** — use `content` + `key_findings` + `metadata`.

---

## Common Failure Patterns (from Sep 18 session)

| Attempted | Actual Column | Error |
|-----------|---------------|-------|
| `title` | `topic` (second_brain) | column "title" does not exist |
| `tags` as string | `tags` as `text[]` | need ARRAY[] literal |
| `target` | `target_agent` (knowledge_bridge) | column "target" does not exist |
| `session_id` | `training_topic` (agent_dreams) | column "session_id" does not exist |
| `dream_data` | `content`/`key_findings`/`metadata` | column "dream_data" does not exist |

---

## Complete FAIL Escalation Protocol — Corrected INSERT Sequence

```sql
-- Step 1: second_brain
INSERT INTO public.second_brain (topic, category, content, confidence, source, verification, expires_at, tags, session_id)
VALUES ('...', 'sbos-health', '...', 'high', 'harness-automation', 'live-db-verified', NOW()+INTERVAL '14 days', ARRAY['harness','sbos-health','stagnation'], '...');

-- Step 2: knowledge_bridge
INSERT INTO public.knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '{"escalation":"...","summary":"...","top_stale_tasks":[...]}', 'high', NOW());

-- Step 3: agent_dreams
INSERT INTO public.agent_dreams (agent, category, training_topic, title, content, key_findings, metadata, created_at)
VALUES ('altair', 'sbos-health', '...', '...', '...', '...', '{}', NOW());
```

---

## Dangling Reference Note

The main skill's Complete FAIL Escalation Protocol references:
> "Run the 3 diagnostic queries in `references/harness-fail-diagnostic-queries.md`"

This file **does not exist** in the references directory. The actual diagnostic queries are in `references/harness-diagnostic-queries.md`. Update the skill to reference the correct filename.