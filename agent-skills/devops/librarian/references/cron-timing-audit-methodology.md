# Cron Timing Audit Methodology

## Purpose
Systematic approach to auditing cron congestion, identifying broken automation loops, and designing spread-out replacement schedules under SBOS central control.

## The Problem Pattern
High-frequency loops (every 30 min, */5, */10, */15) often:
- Exist on paper but are dead/paused
- Create blanket congestion at :00 and :30 minutes
- Mask actual delivery failures (messages pile up silently)

## Audit Steps

### 1. Inventory all cron sources
```bash
# User crontab
crontab -l

# System crons
ls /etc/cron.d/
cat /etc/cron.d/*

# Hermes crons
cronjob action='list'

# Systemd timers
systemctl list-timers --all
```

### 2. Parse into minute-of-day congestion map
Use the Python script from session (see `scripts/cron_congestion_audit.py`) to expand cron expressions into actual execution minutes and count collisions per slot.

### 3. Identify dead loops
Cross-reference cron schedule with actual delivery metrics:
- Outbox: `SELECT AVG(EXTRACT(EPOCH FROM (NOW() - created_at))) FROM outbox WHERE delivered_at IS NULL`
- Look for: average age >> cron interval, messages pending > 24h

### 4. Map critical system events
Before scheduling replacements, note:
- Fixed system crons (knowledge sync at 6:05am, 5pm)
- Business-hour sends (outreach 8-11am)
- Heavy batch windows (daily runners, pipeline grades)

### 5. Design spread-out replacements
Rules of thumb:
- **Avoid :00 and :30** — blanket congestion from */2, */5, */10, */15, */30
- **Use offsets: :20, :40, :50** — after major system events complete
- **Cluster weekly work on weekends** — Saturday/Sunday mornings
- **Deepnight (2-5am) for cleanup** — lowest contention

### 6. Implement under SBOS control
- Create SBOS goal/project/tasks for the new cadence
- Schedule via Hermes cron with SBOS task IDs in prompts
- Dashboard becomes source of truth for "what should be running"

## Key Metrics to Track Post-Migration
- Outbox delivery lag (target: < 4 hours avg)
- Pending message count (target: < 50)
- SBOS task completion rate (target: > 80%)
- Cron congestion at new slots (should be < 5 executions)

## Example: Librarian Migration (2026-09-01)
- **Dead loop**: `altair-librarian-loop` (paused Jul 20, last ran Jul 16)
- **Impact**: 180 pending outbox, 44.6h avg age
- **Replacement**: 3x daily at 6:20am, 12:30pm, 6:20pm + 4 weekly cleanup
- **SBOS tracking**: Goal 22, Project 16, 6 active tasks
- **Timing rationale**: All slots avoid :00/:30 and known heavy windows

## Template: Cron Replacement Checklist
```
[ ] Dead loop identified and confirmed (metrics + cron status)
[ ] All system cron sources inventoried
[ ] Congestion map generated
[ ] Critical system events mapped
[ ] Replacement slots chosen with offsets
[ ] SBOS goal/project/tasks created
[ ] Hermes crons scheduled with SBOS task references
[ ] Baseline metrics captured
[ ] First 3 runs monitored and verified
[ ] Dashboard reflects new cadence
```