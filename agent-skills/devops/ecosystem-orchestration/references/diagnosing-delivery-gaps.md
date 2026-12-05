# Diagnosing Agent-to-Brian Delivery Gaps

Root cause analysis of why Brian sees nothing from agents, based on the Jul 20, 2026
blackout where every dream, prep, summit, and hourly analysis ran but produced zero
visible output.

## The Two-Gap Architecture

The delivery chain has TWO distinct gaps. Fixing only one still results in silence.

```
Agent runs dream
  ↓ writes to altair.agent_dreams (PostgreSQL)    ← GAP 1: nobody reads this for Brian
  ↓
altair-hourly-analysis (Hermes cron)
  ↓ pushes to Redis successbrian:outbox            ← GAP 2: this job never ran (no model/provider)
  ↓
successbrian-svc daemon
  ↓ sends to Telegram                              ← WORKS (after svc restart)
  ↓
Brian replies
  ↓ writes to successbrian:inbox:<agent>           ← WORKS (svc does this)
  ↓
? something reads Redis and forwards to A2A hub    ← GAP 3: was missing, now fixed
  ↓
Agent polls A2A hub and sees reply
```

## Gap 1: Dreams Write to DB, Nobody Reads for Brian

Every dream cycle in the ecosystem has `deliver=local`. The agent runs, produces
output, writes to `altair.agent_dreams`, and the output dies there.

**Symptom:** Brian says "I hear nothing from dreams, saturday preps, summits."

**Fix:** Build a morning digest cron job (e.g. 6:30am) that:
1. Queries `altair.agent_dreams WHERE dream_at > NOW() - INTERVAL '24h'`
2. Queries `altair.shift_briefing_logs WHERE logged_at > NOW() - INTERVAL '24h'`
3. Queries `altair.dev_tasks WHERE completed_at > NOW() - INTERVAL '24h'`
4. Formats a concise report
5. Pushes to `successbrian:outbox` via Redis

Also change the saturday-prep and summit jobs to deliver via Redis queue
instead of deliver=local.

## Gap 2: Cron Jobs With No Model/Provider Never Run

**Symptom:** A cron job shows `enabled: True` but `last_status: None`,
`last_run_at: None`, and `next_run_at` is frozen in the past.

**Root cause:** The Hermes scheduler can't schedule a job with `model: None`
and `provider: None` — there's no model to invoke for the agent session.

**Fix:**
```python
j['model'] = 'deepseek-chat'
j['provider'] = 'deepseek'
j['schedule']['expr'] = '30 * * * *'
j['schedule']['display'] = '30 * * * *'
j['next_run_at'] = '2026-07-20T06:30:00-05:00'  # next upcoming tick
j['last_status'] = None
j['last_error'] = None
```

## Gap 3: Redis Inbox → A2A Hub Missing (FIXED Jul 20)

When Brian replies on Telegram, the svc writes to `successbrian:inbox:<agent>`
in Redis. But agents (especially remote ones like Meghan on Alpha) poll the
A2A hub, not this Redis instance. No bridge existed.

**Fix:** `/home/successbrian/scripts/redis-inbox-a2a-bridge.py` installed as
`redis-inbox-a2a-bridge.service`. Polls Redis every 3s, maps short agent names
to A2A hub IDs, forwards via `message/send` with proper payload format.

## Quick Symptom-to-Gap Mapping

| Brian says | Likely gap(s) | Check |
|-----------|--------------|-------|
| "I'm not getting hourly messages" | Gap 2 — cron job has no model/provider | `profiles/altair/cron/jobs.json` → `altair-hourly-analysis` → `model` and `provider` fields |
| "I hear nothing from dream cycles" | Gap 1 — deliver=local, nobody reads DB | `deliver` field on dream jobs → all `local` |
| "I hear nothing from Saturday" | Gap 1 + Gap 2 — prep jobs deliver=local + summit jobs never ran | Same as above |
| "Meghan doesn't respond to my replies" | Gap 3 — Redis inbox → A2A bridge was missing | `systemctl status redis-inbox-a2a-bridge` |
| "Nobody responds to @mentions" | Gap 3 — same bridge, affects all agents | Check `/tmp/redis-inbox-a2a-bridge.log` for "Routed to" lines |
| "Messages queued but never arrive" | `successbrian-svc` process is stale | `ps aux | grep successbrian-svc` — compare PID age with binary mtime |
