# AnythingLLM Conflict Audit Update — 2026-08-31

## Schema Migration Completed
- **Problem**: `question_loop.py` reads `ecosystem_central.public.questions` but cron jobs/skills wrote to `altair.question_engine` (dead table), causing 3 questions to accumulate unrouted for 10 days.
- **Fix**: 
  1. Migrated 3 rows from `altair.question_engine` → `ecosystem_central.public.questions` (IDs 441-443)
  2. Dropped `altair.question_engine` table
  3. Updated all INSERT references in cron jobs and skills to target `ecosystem_central.public.questions`
  4. Updated `question_loop.py` verification (no change needed — it was already correct)

## Cron Jobs Updated (Write Operations)
Updated prompts for these jobs to use `ecosystem_central.public.questions`:
- `4f3fcdb3c759` — 6am AnythingLLm audit  
- `2941b6a3beaa` — 9am morning huddle
- `39dc6da1a0f6` — 8am dream cycle
- `9898cc8c2bf2` — weekly-goals-review (read query)

## Reference Docs Updated
- `skills/maintenance/anythingllm-conflict-audit/SKILL.md` — QUEUE CONFLICTS section
- `skills/devops/ecosystem-orchestration/references/conflict-resolution.md`  
- `skills/devops/anythingllm-workspace-health/references/conflict-detection.md`
- `skills/devops/anythingllm-workspace-health/SKILL.md`

## Verification Steps
1. Confirm `altair.question_engine` table does NOT exist:  
   `psql -U successbrian -d altair -c "\dt altair.question_engine"` → should return "Did not find any relation"

2. Confirm migrated rows exist in correct table:  
   `PGPASSWORD='Writer2026X' psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "SELECT id, source_agent, status, answered_at FROM public.questions WHERE id IN (441,442,443);"`

3. Confirm cron jobs use correct syntax:  
   `grep -r "INSERT INTO ecosystem_central.public.questions" /home/successbrian/.hermes/profiles/altair/skills/` and `/home/successbrian/.hermes/profiles/altair/cron/jobs.json`

4. Confirm `question_loop.py` still points to correct DB:  
   `grep -A2 -B2 "dbname.*ecosystem_central" /home/successbrian/.hermes/scripts/question_loop.py`

## Notes
- The altair DB still owns `agent_dreams`, `knowledge_bridge`, and personal context tables
- `ecosystem_central` is the fleet-wide shared layer for cross-agent communication
- This resolves the split-brain where questions were written to one table but read from another