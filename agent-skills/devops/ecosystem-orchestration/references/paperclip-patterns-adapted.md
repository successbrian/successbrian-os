# Paperclip Patterns Adapted — Jul 28, 2026

What we learned from studying paperclipai/paperclip (44K GitHub stars) and adapted for SBOS.

## Paperclip's Architecture

Paperclip structures AI agent teams as companies with roles: CEO (strategy/approval), CTO (architecture), Engineer (builds), QA (verification), Designer, Marketer. Goals → projects → tasks → agents execute. Board approval gates before spawning agents. Budget tracking per agent.

## What Paperclip Has That We Adapted

### QA Verification (implemented)
Paperclip's QA agent only verifies, never builds. We implemented verify_result() in crewai_worker.py that rejects generic completions. Result must include WHAT WAS DONE, WHAT CHANGED, VERIFICATION.

### CEO Delegation (goal 264)
Paperclip CEO "MUST delegate, never write code."

### CheckResult System (implemented)
Paperclip's CheckResult {name, status: pass|warn|fail, message, canRepair, repair()}. We built sbos_checks.py with 4 checks, auto-repair, every 30 min.

### Board Approval Gate (goal 265)
Paperclip requires board approval before CEO can grow the team.

## What We Built That Paperclip Doesn't Have

### Improvement Velocity (0-100 FLYING)
Paperclip tracks cost. We track improvement. 23 verified metric deltas in 24 hours, scored 0-100.

### Goal Resilience (3 approaches before escalating)
Paperclip retries same task 3x, marks exhausted. We try 3 DIFFERENT strategies, then escalate to Brian.

### Intel Inbox (serendipity capture)
Every quality gate rejection captured, auto-categorized, builds patterns over time.

### Completion Loop Detection
Worker refuses to re-complete tasks done in last 2 hours.

## Key Files
- /home/successbrian/scripts/financial/crewai_worker.py — QA gate + loop detection
- /home/successbrian/scripts/sbos_checks.py — CheckResult system
- /home/successbrian/scripts/goal_resilience.py — 3-approach resilience
- /home/successbrian/scripts/improvement_velocity.py — 0-100 FLYING scoring
