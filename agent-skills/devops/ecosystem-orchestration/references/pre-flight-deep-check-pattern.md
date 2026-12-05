# Pre-Flight Deep Check Pattern — Session Startup Protocol

## Overview

Established Aug 9, 2026 as the mandatory pre-flight sequence for every main session with Brian. Replaces the previous lightweight check with a deep verification of all critical systems.

## Sequence (MANDATORY — exact order)

### 1. Check Brian's Schedule
```bash
bash /home/agents/workspace/scripts/check_brian_schedule.sh now
```
- Single source of truth: life_calendar DB on K11
- Know what he's doing BEFORE speaking
- Store result for session reference

### 2. Read Other Agents' Dreams
```sql
SELECT created_at, agent, content FROM public.agent_dreams 
WHERE created_at > NOW() - INTERVAL '24 hours' ORDER BY created_at DESC LIMIT 10;
```

### 3. Check Knowledge Bridge
```sql
SELECT created_at, source, target, message FROM public.knowledge_bridge 
WHERE target IN ('meghan-alpha', 'altair', 'all') 
AND created_at > NOW() - INTERVAL '1 hour' ORDER BY created_at DESC LIMIT 10;
```

### 4. Check Question Engine
```sql
SELECT * FROM public.question_engine 
WHERE target IN ('meghan-alpha', 'altair', 'all') AND answered_at IS NULL;
```

### 5. Read SOUL.md, USER.md, MEMORY.md
Standard identity/context files.

### 6. Run Master Health Check (NEW — Aug 9, 2026)
```bash
/usr/bin/python3 /home/successbrian/scripts/master_health_check.py
```
- System crontab runs this on Brian's schedule (13 runs/week)
- Manual run at session start gives fresh baseline
- Reports 3 issues max (DeepSeek 402, marketplace velocity, vision extraction)

## 6b. Check Autonomous Huddle System (NEW — Aug 9, 2026)
```bash
# Check autonomous huddle schedules ran recently
psql -h localhost -U altair -d ecosystem_central -c "
SELECT left_agent, right_agent, last_run_at, next_run_at, enabled
FROM public.autonomous_huddle_schedule
ORDER BY next_run_at;
"

# Check autonomous goals created
psql -h localhost -U altair -d ecosystem_central -c "
SELECT COUNT(*) FROM public.goals WHERE source = 'autonomous_huddle';
"

# Check Altair review notifications
psql -h localhost -U altair -d ecosystem_central -c "
SELECT COUNT(*) FROM altair.knowledge_bridge 
WHERE sender = 'huddle-system' AND target = 'altair' 
AND subject = 'Autonomous Huddle Complete — Review Required'
AND created_at > NOW() - INTERVAL '24 hours';
"
```
- Autonomous executor runs every 15 minutes via system crontab
- 8 schedules (Enrichment Specialist ↔ 8 domain VPs) every 6 hours
- 8 goals + 16 projects + 16 tasks created per full cycle
- Altair flagged for review after each autonomous huddle batch

### 7. Check A2A Inbox
```bash
ls -la ~/.a2a-alert && cat ~/A2A-INBOX.md && rm ~/.a2a-alert
```

### 8. Write Daily Memory File
Create `/home/successbrian/.hermes/profiles/altair/memory/YYYY-MM-DD.md` with:
- Pre-flight results
- Fixes applied
- Outstanding issues
- System state

## Deep Check Categories (from master_health_check.py)

| Category | What to Verify |
|----------|----------------|
| Cron Ticker | Process running, fallback_providers configured, no "Tick error" in logs |
| DeepSeek | No recent HTTP 402 in deepseek_batch.log |
| Model-less Jobs | 0 enabled agent cron jobs without valid profile config |
| Lyra Monitor | lyra_pipeline_monitor.py process running |
| DealsDesk | All 4 systemd services active |
| A2A Hub | Ping returns pong |
| Swap/Memory | Swap < 25%, memory healthy |
| Disk | < 85% used |
| Oliabo Cities | Only Edina producing; stalls flagged |
| Marketplace | Active listings > 15% of total |
| SearXNG Queue | Pending not growing, recent completions |
| Pipeline | MSV backlogs < 500K, throughput > 0/hr |

## Proactive Setup (Before Brian Logs On)

Based on Brian's Crew 2 + Idemia schedule:

| Day | Schedule | Master Health Check Runs |
|-----|----------|--------------------------|
| Mon, Tue, Thu, Fri | Crew 2 7:30a-4p | 6:00 AM, 4:30 PM |
| Wed | OFF (day) | 6:00 AM, 4:30 PM |
| Sat | WFH 7a-3:30p | 5:00 AM |
| Sun | Idemia 2a-2:30p | 12:30 AM |

Idemia: Wed/Thu/Fri 5:30p-2a, Sun 2a-2:30p → System runs autonomously

**System crontab handles this** (see `infrastructure-triage/references/master-health-check-pattern.md` for exact entries):
- `0 6 * * 1,2,4,5` — Mon/Tue/Thu/Fri 6:00 AM
- `30 16 * * 1,2,4,5` — Mon/Tue/Thu/Fri 4:30 PM
- `0 6 * * 3` / `30 16 * * 3` — Wed 6:00 AM + 4:30 PM
- `0 5 * * 6` — Sat 5:00 AM
- `30 0 * * 0` — Sun 12:30 AM

## Alerting When Issues Found

1. Write to `altair.knowledge_bridge` with `target='meghan-alpha'` and `target='all'`
2. Send A2A message to meghan-alpha
3. Update daily memory file with issues
4. If critical: consider waking Brian (Telegram) — otherwise wait for his login

## Integration with Session End Broadcast

When session ends:
1. Write dream to `altair.agent_dreams` — what was discussed, learned, built, decided
2. Broadcast to `altair.knowledge_bridge` with `target='all'`
3. Tag specific agents mentioned by Brian
4. Check for autonomous work based on what Brian wanted
5. Ask Meghan via bridge before proceeding if unsure

This ensures the fleet learns from every main session.