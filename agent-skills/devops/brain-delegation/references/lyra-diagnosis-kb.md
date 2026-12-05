# Lyra's DeepSeek Diagnosis & Knowledge Base

## Architecture

Lyra is the ecosystem health watchdog. When a systemd service fails to restart 3+ times, Lyra asks DeepSeek to diagnose WHY before escalating.

```
Service down
  ↓
Lyra restarts (attempt #1-2)
  ↓
Still down after 3 attempts
  ↓
🧠 DEEPSEEK DIAGNOSES
  → Reads journalctl logs (last 80 lines)
  → Returns: ROOT CAUSE + FIX + CONFIDENCE
  ↓
HIGH confidence + safe fix → Lyra auto-applies it
  ↓
Service comes back → logged as auto-healed ✅
  ↓
Fix doesn't work or Medium/Low confidence
  → Diagnosis written to altair.lyra_diagnoses
  → Escalated to ALTAIR with full context
  → Altair reads: "vera_enricher missing unit file, needs ~/.config/systemd/user/vera_enricher.service"
  → Altair fixes it or escalates to Brian
```

## Knowledge Base Table

`altair.lyra_diagnoses` in `llm_trainer`:

| Column | Purpose |
|--------|---------|
| service_name | Which service failed |
| root_cause | DeepSeek's diagnosis |
| suggested_fix | What command/action to try |
| confidence | High/Medium/Low |
| fix_attempted | Did Lyra try the fix? |
| fix_worked | Did the service come back? |
| journal_snippet | First 500 chars of logs |
| diagnosed_at | Timestamp |

## KB Lookup (Before Calling DeepSeek)

Before asking DeepSeek, Lyra checks the knowledge base:
```sql
SELECT root_cause, suggested_fix, confidence, fix_worked
FROM altair.lyra_diagnoses
WHERE service_name = '<name>'
ORDER BY diagnosed_at DESC LIMIT 3;
```

If a prior fix worked (`fix_worked = true`), Lyra reuses it without burning an API call. Returns `from_kb: true` in the diagnosis dict.

## DeepSeek API Integration

- Endpoint: `https://api.deepseek.com/v1/chat/completions`
- Model: `deepseek-chat` (fast, cheap — $0.14/M input, $0.28/M output)
- Key: `DEEPSEEK_API_KEY` from `~/.hermes/profiles/altair/.env`
- Prompt format: system administrator diagnosing a failing systemd service on Ubuntu 24.04

## Safe Fix Auto-Apply

Lyra only auto-applies fixes that match BOTH:
1. Confidence = "High"
2. Command starts with a safe pattern: `systemctl restart`, `rm -rf /tmp`, `mkdir -p`, `chmod`, `chown`, `pip install`, `npm install`

All other fixes are logged but require manual intervention (Altair).

## Escalation Ladder

| Failures | Action |
|----------|--------|
| 1-2 | Restart service |
| 3 | DeepSeek diagnosis + try fix if safe |
| 3-4 | Escalate to ALTAIR (write to agent_daily_status) |
| 5-6 | Escalate to MEGHAN |
| 7+ | BRIAN gets ONE line in report (if money-blocking) |

## "Restart Didn't Stick" Detection

After each cycle, Lyra checks: was this service restarted last cycle AND still down now? If yes, logs "RESTART DIDN'T STICK" and increments escalation faster.

## Cron

- `lyra-auto-restart` — Hermes cron, every 10 min, `no_agent=true`
- `deliver: local` — SILENT, never notifies Brian
- Script: `scripts/lyra_watchdog.py`

## Replacement for OpenClaw Cron Jobs

Two OpenClaw cron jobs were DISABLED (they were spamming Brian's Telegram every 30 min with health reports):
- `gamma-pipeline-healthcheck` (runs 4x/day, sessionKey routed to Telegram DM)
- `lyra-workflow-cycle` (runs every 30 min, same routing)

Both replaced by silent Hermes crons. See `openclaw-infrastructure` skill for the Telegram spam pitfall and safe-disable procedure.
