# Question Engine Schema (llm_trainer database, altair schema)
# Verified: 2026-09-16 by Altair (Task 204 implementation)
# IMPORTANT: Schema drift trap — task descriptions may reference different column names!

## Table: altair.question_engine (in llm_trainer DB)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | Primary key |
| question | text | The question text |
| target | text | **Maps to "routed_to" in task descriptions** — target agent (gemini, brian, openai, deepseek, etc.) |
| category | text | |
| priority | text | high/medium/low/critical |
| status | text | pending/answered/resolved/duplicate/archived |
| asked_at | timestamp | When question was asked |
| answered_at | timestamp | When answered |
| answer | text | The answer |
| answer_source | text | Which LLM answered |
| answer_confidence | text | Confidence level |
| asked_by | text | **Maps to "source_agent" in task descriptions** — who asked (altair, oliabo-lead, altair-9am-huddle, etc.) |
| context | text | Additional context; used for decay annotations |
| follow_up | text | |
| created_at | timestamp | Creation timestamp |
| resolved_at | timestamp | Resolution timestamp |

## Common Schema Drift Pitfall
Task descriptions for QE tasks may reference columns like `source_agent` and `routed_to` that DO NOT EXIST on this table. Always verify via:
```sql
SELECT column_name FROM information_schema.columns WHERE table_name = 'question_engine';
```
Actual columns: `asked_by` (→source_agent), `target` (→routed_to).

## Archival Criteria (Task 204)
- Archive: created_at < NOW() - INTERVAL '30 days' AND asked_by IN ('oliabo-lead', 'altair', 'intel-scraper') AND target IN ('gemini', '', 'openai', 'deepseek')
- Decay: created_at < NOW() - INTERVAL '14 days' AND status IN ('pending','answered','resolved') AND priority IN ('high','medium')
