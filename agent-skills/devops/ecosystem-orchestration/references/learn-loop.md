# Learning Loop — PostgreSQL → AnythingLLM Sync

Created Aug 19, 2026. Constant learning: every new learning/decision from PostgreSQL sources gets pushed to AnythingLLM so the knowledge base grows.

## Script
`/home/agents/workspace/scripts/learn_loop.py`

## Cron
`constantly-learning-loop` (every 30m, no_agent)

## Sources Ingested
| Table | Window | Key Columns |
|-------|--------|-------------|
| `public.agent_learnings` | all | topic, content |
| `altair.agent_dreams` | 24h | agent_name, dream_type, summary |
| `public.huddle_sessions` | 24h, completed | focus, summary |
| `public.deliberation_agent_learnings` | all | topic, content |
| `public.empirical_learning_ledger` | where learned_rule exists | task_category, action_signature, learned_rule |

## Dedupe
Tracks in `public.knowledge_sync_log` (UNIQUE on source_table + source_id) — idempotent, re-runnable.

## Output
Creates AnythingLLM raw-text documents titled `learning-{topic}-{timestamp}-{source_id}` with source provenance.

## Verified
Initial run: 34 learnings synced to AnythingLLM in 6s (4 source tables).

## Integration
- Runs autonomously every 30 minutes
- `agent-architecture` now requires agents write learnings to PostgreSQL (not files)
- AnythingLLM becomes the growing knowledge base for the decision gate