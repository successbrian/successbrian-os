# Librarian Loop — Automated Ecosystem Health System

## Architecture

Two-layer monitoring system that runs autonomously, especially during Crew 2 hours (Mon-Fri 8am-4:30pm CT) when Brian is working and unavailable.

## Layer 1: Mechanical (every 30 min, no LLM)

Script: `scripts/librarian_check.py`
Cron: `altair-librarian-loop` (every 30 min, all days)

Checks:
1. Delegated task status — stuck tasks in people.tasks
2. Unreviewed discrepancies — auto-resolve notes matching known policies
3. Training process alive — pgrep train_altair_brain
4. New error logs — last hour across all profiles
5. Morning knowledge sweep due — flag if daily sweep hasn't run
6. Disk usage — alert if >85%

Behavior:
- **Crew 2 hours**: Aggressive auto-resolve. Only surface critical/important. Auto-escalate stuck tasks to DeepSeek.
- **Off-hours**: Conservative. Surface more. Ask Brian before acting.

Silent when healthy (exit 0 with empty stdout). Alerts only when something needs attention.

## Layer 2: Intelligent (Mon-Fri 10am + 2pm, LLM-powered)

Cron: `altair-crew2-deep-check`
Model: deepseek-v4-pro
Schedule: `0 10,14 * * 1-5`

Actions:
1. Read training log — step, loss, ETA
2. Query unreviewed discrepancies
3. Query delegated task status
4. Auto-resolve: UPDATE any 'note' discrepancies matching known Brian policies (no cloud, no GPU, CPU-only on Alpha, free tiers preferred)
5. Surface: ≤3 bullet points for Brian at Crew 2, prioritized by business impact
6. Record: log auto-resolutions to librarian_state.json

## Companion Crons

| Cron | Job | Frequency | Mode |
|------|-----|-----------|------|
| 39ddeaec7092 | altair-training-watchdog | Every 10 min | Silent when healthy |
| 5383592a2776 | altair-training-status | Every 2h | Formatted update |
| fbc354d859b4 | altair-librarian-loop | Every 30 min | Silent when healthy |
| 15688fb5e51c | altair-crew2-deep-check | Mon-Fri 10am+2pm | LLM deep analysis |

## Crew 2 Mode vs Off-Hours

| Behavior | Crew 2 (Mon-Fri 8am-4:30pm) | Off-Hours |
|----------|------------------------------|-----------|
| Auto-resolve notes | Yes, if matching known policies | No, surface for Brian |
| Surface threshold | Critical/important only | All unreviewed |
| Stuck task handling | Auto-escalate to DeepSeek API | Surface to Brian |
| Knowledge sweep | Run if due (7-10am window) | Skip, defer to next Crew 2 |
| Alert format | ≤3 bullets, business-impact first | Full detail |
| Provider for deep check | deepseek-v4-pro | N/A (no deep check off-hours) |

## State Tracking

File: `models/altair-brain-v1/librarian_state.json`

```json
{
  "last_sweep": "2026-07-05T07:00:00",
  "alerts_sent": [{"time": "...", "alerts": [...]}],
  "auto_resolved": ["Auto-deferred 3 note-level discrepancies"]
}
```
