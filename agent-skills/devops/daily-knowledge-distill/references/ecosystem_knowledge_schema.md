# altair.ecosystem_knowledge Schema (verified Aug 27)

Use this when planning the multi-row INSERT in the distill session. **Run `\d altair.ecosystem_knowledge` first** — schemas drift between sessions.

## Columns (current as of Aug 27, 2026)

| Column | Type | Nullable | Default |
|--------|------|----------|---------|
| id | integer | NOT NULL | sequence |
| distill_date | date | NOT NULL | CURRENT_DATE |
| source_agent | text | NOT NULL | — |
| knowledge_type | text | NOT NULL | — |
| domain | text | NOT NULL | 'general' |
| title | text | NOT NULL | — |
| detail | text | NOT NULL | — |
| keywords | text[] | nullable | '{}' |
| linked_agents | text[] | nullable | '{}' |
| archived_to_llm | boolean | nullable | false |
| created_at | timestamptz | nullable | now() |

## Valid knowledge_type values (CHECK constraint)

`pipeline_pattern`, `market_intel`, `technique_won`, `technique_lost`, `data_quality_fix`, `integration`, `content_idea`, `agent_lesson`, `cross_pollination`, `config_optimization`

## Common INSERT mistakes (Aug 27)

- ❌ `confidence numeric` — column does NOT exist (Aug 27 error)
- ❌ `ON CONFLICT (id) DO NOTHING` — no unique constraint, only PK; safe to omit
- ❌ `ARRAY[]` without cast in mixed batch — "cannot determine type of empty array"
- ❌ `distill_date = NULL` — column is NOT NULL
- ✅ `distill_date = CURRENT_DATE` (recommended) or omit to get the default

## Safe batch INSERT template

```sql
INSERT INTO altair.ecosystem_knowledge
  (distill_date, source_agent, knowledge_type, domain, title, detail, keywords, linked_agents)
VALUES
  (CURRENT_DATE, 'agent1', 'data_quality_fix', 'leads', 'Title 1', 'Detail 1', '{"k1","k2"}', '{"agent2","agent3"}'),
  (CURRENT_DATE, 'agent1', 'pipeline_pattern', 'enrichment', 'Title 2', 'Detail 2', '{"k3"}', '{"agent4"}');
```

If ANY row in the batch fails, the WHOLE batch is rolled back. Verify schema with `\d` once at the top of the session.

## Indexes to know

- `ecosystem_knowledge_pkey` (id)
- `idx_ek_distill_date` (distill_date) — fast "today's knowledge" queries
- `idx_ek_source` (source_agent) — fast per-agent audit
- `idx_ek_type` (knowledge_type) — fast type-bucketed reports
