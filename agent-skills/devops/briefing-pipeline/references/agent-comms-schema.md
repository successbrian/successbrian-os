# Agent communications schema-first reference

Use this before reading or writing agent dreams, Knowledge Bridge rows, or Question Engine rows. Do not guess legacy column aliases; schema drift can turn a valid-looking query into silent empty results.

## Current live schemas (verified 2026-09-11)

### `altair.agent_dreams`

- `id`
- `agent_name`
- `dream_at`
- `category`
- `summary`
- `key_findings` (text[])
- `dev_tasks_created`
- `skills_patched`
- `memories_updated`
- `mood`
- `next_dream_focus`
- `full_log`

Useful read:

```sql
SELECT id, agent_name, dream_at, category, summary, key_findings
FROM altair.agent_dreams
WHERE dream_at > NOW() - INTERVAL '24 hours'
ORDER BY dream_at DESC;
```

### `altair.knowledge_bridge`

- `id`
- `from_agent`
- `to_agent`
- `category`
- `title`
- `detail`
- `actionable`
- `status`
- `created_at`
- `read_at`
- `actioned_at`
- `urgency`

Useful reads:

```sql
SELECT id, from_agent, to_agent, title, detail, actionable, urgency, created_at
FROM altair.knowledge_bridge
WHERE to_agent IN ('altair', 'all')
  AND created_at > NOW() - INTERVAL '1 hour'
ORDER BY created_at DESC;

SELECT id, from_agent, to_agent, title, detail, actionable, urgency, created_at
FROM altair.knowledge_bridge
WHERE to_agent IN ('altair', 'all')
  AND actionable = true
ORDER BY created_at DESC;
```

### `altair.question_engine`

- `id`
- `question`
- `target`
- `category`
- `priority`
- `status`
- `asked_at`
- `answered_at`
- `answer`
- `answer_source`
- `answer_confidence`
- `asked_by`
- `context`
- `follow_up`
- `created_at`
- `resolved_at`

Useful read:

```sql
SELECT id, question, target, category, priority, status, asked_by, context, asked_at
FROM altair.question_engine
WHERE target IN ('altair', 'all')
  AND answered_at IS NULL
ORDER BY created_at DESC;
```

## Schema verification pattern

When a query fails or returns unexpected empty results, inspect the live schema before retrying:

```sql
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'altair'
  AND table_name = '<table_name>'
ORDER BY ordinal_position;
```

There are multiple Knowledge Bridge table variants in the ecosystem. Confirm the database, schema, and columns before using a query copied from another agent or an old reference.

## Output discipline

- Report only actionable deltas in a brief; do not dump raw tables.
- Never include database credentials in logs, references, or user-facing output.
- If a scheduled brief has no new actionable delta, suppress delivery according to the job's silence rule.
