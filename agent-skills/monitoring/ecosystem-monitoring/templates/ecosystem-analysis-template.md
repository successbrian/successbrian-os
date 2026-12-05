# Ecosystem Analysis Template

## Context
[Brief description of when/why this analysis was run]

## Checks Performed
### System Resources
- Disk usage: `df -h`
- Memory: `free -h`
- Load average: `uptime`

### Database Queries
- [Agent] outbox messages in last 24h: `SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='[agent]' AND created_at > NOW() - INTERVAL '24 hours';`
- Telegram delivery status: `SELECT COUNT(*) FROM public.successbrian_outbox WHERE telegram_message_id IS NOT NULL AND created_at > NOW() - INTERVAL '24 hours';`
- [Other relevant queries]

### Service Status
- systemctl status for key services
- Process checks for key agents

### API Checks
- AnythingLLM endpoint verification
- Redis queue status

## Key Findings
- [Signal 1]: [brief finding]
- [Signal 2]: [brief finding]
- [etc]

## Fixes Applied
- [Fix 1]: [what was fixed]
- [Fix 2]: [what was fixed]
- [etc]

## Questions for Brian
1. [Question 1]
2. [Question 2]
   [Each question pushed separately to Redis queue priority=3]

## Redis Queue Updates
- Pushed analysis signal (priority=2)
- Pushed [N] questions separately (priority=3 each)

## Techniques Used
- [Technique 1]: [brief description]
- [Technique 2]: [brief description]
- [etc]