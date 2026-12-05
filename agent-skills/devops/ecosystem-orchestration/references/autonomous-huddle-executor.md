# Autonomous Huddle Executor — Reference

**Script:** `/home/successbrian/scripts/autonomous_huddle_executor.py`
**Cron:** `*/15 * * * * /usr/bin/python3 /home/successbrian/scripts/autonomous_huddle_executor.py >> /home/successbrian/logs/autonomous_huddle.log 2>&1`
**Database Tables:** `public.autonomous_huddle_schedule`, `public.huddle_sessions`, `public.huddle_messages`, `public.huddle_agreements`, `public.huddle_tasks`, `public.huddle_reviews`, `public.huddle_notifications`, `public.goals`, `public.projects`, `public.tasks`

## Purpose
Fully autonomous cross-VP huddle execution. Runs every 15 minutes, checks `autonomous_huddle_schedule` for due huddles, runs 3-round deliberation via A2A between Enrichment Specialist (left) and each domain VP (right), extracts agreements, creates SBOS goals/projects/tasks, flags Altair for review.

## Flow
1. **Check due schedules** — `next_run_at <= NOW()` and `enabled = true`
2. **Start session** — `start_cross_vp_huddle()` with templates from schedule
3. **Deliberation (3 rounds)** — Left agent speaks → A2A to right agent → right agent speaks → A2A to left agent (with 3s delays)
4. **Extract agreements** — Parse deliberation messages, create `huddle_agreements`
5. **Create SBOS hierarchy** — Goals (source='autonomous_huddle') → Projects (2 per goal, one per agent) → Tasks (1 per project, worker_type='analyst')
6. **Flag Altair** — knowledge_bridge notification with session summary + review checklist
7. **Update schedule** — `last_run_at = NOW()`, `next_run_at = NOW() + 6 hours`

## Cron Schedule (6-hour cadence = 4 runs/day per pair)
| Left Agent | Right Agent | Focus |
|------------|-------------|-------|
| enrichment-specialist | oliabo-lead | Oliabo city targeting & lead qualification |
| enrichment-specialist | gotbackup | Got Backup target professions & geo priorities |
| enrichment-specialist | onetrade | Crypto trader/MLM archetype detection |
| enrichment-specialist | lynked-up | LynkedUP professional demographics |
| enrichment-specialist | dealsdesk | Hardware sourcing & pricing intelligence |
| enrichment-specialist | real-estate-lead | Tax lien investor & property owner profiling |
| enrichment-specialist | monetization-specialist | Revenue funnel optimization |
| enrichment-specialist | vera | Vera verification pipeline requirements |

## Key Implementation Details
- **A2A messaging** via `huddle-orchestrator-{agent}` sender identity
- **3s delay** between rounds to allow agent response
- **Goal auto-generation** from templates if not provided
- **SBOS creation**: Goal → 2 Projects (one per agent) → 1 Task per project (analyst worker_type)
- **Altair review flag**: knowledge_bridge notification with review checklist
- **Schedule update**: 6-hour rolling window (next_run_at = NOW() + 6h)

## Verification Queries
```sql
-- Check autonomous sessions
SELECT COUNT(*) FROM public.huddle_sessions WHERE initiated_by = 'autonomous';

-- Check goals created
SELECT COUNT(*) FROM public.goals WHERE source = 'autonomous_huddle';

-- Check schedule next runs
SELECT left_agent, right_agent, last_run_at, next_run_at 
FROM public.autonomous_huddle_schedule WHERE enabled = true;
```

## Known Limitations
- Deliberation rounds use simple A2A prompts — agents respond but don't truly "deliberate" in a structured way
- Agreement extraction is template-based — real LLM-based synthesis would be better
- 3-second delays are arbitrary — could be event-driven
- No conflict resolution if two schedules fire simultaneously
- No hysteresis — if a pair has no new issues, it still runs every 6 hours

## Next Run Times
Updated after each execution: `next_run_at = NOW() + interval '6 hours'`
Initial run: 2026-08-09 ~05:46-05:49 CDT
Next expected: ~11:46-11:49 CDT, ~17:46-17:49 CDT, ~23:46-23:49 CDT

## Crew 2 Schedule Alignment (Aug 9, 2026)
Updated to align with Brian's Crew 2 schedule (Mon/Tue/Thu/Fri 7:30am-4pm):
- **6 VPs (Oliabo Lead, Got Backup, Real Estate Lead, OneTrade, DealsDesk, LynkedUP)**: Mon/Tue/Thu/Fri 9:00 AM (Crew 2 days)
- **Vera**: Daily 7:30 AM (avoids 6am stack) — *removed after Vera found non-A2A-capable*
- **Total: 6 huddles/day** (Mon/Tue/Thu/Fri 9am), 24/week
- No 6am stack: 6am health check → 6:30am daily report → 7:30am Vera (removed) → 9am 6 VPs

## Autonomous Huddle Verification (Aug 9, 2026)
First run verification passed all 7 checks:
- 8 autonomous sessions created
- 8 goals + 16 projects + 16 tasks created
- 8 Altair notifications sent
- Schedules updated with next_run_at (+6h)

## Agent A2A Capability Verification
**Critical:** Always verify agents have A2A gateway before scheduling huddles. Vera was initially scheduled but is a standalone Python worker (`vera_enricher.py`), not a Hermes agent with A2A gateway. Removed from schedule after verification.