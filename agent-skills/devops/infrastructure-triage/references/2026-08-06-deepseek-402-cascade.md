# DeepSeek 402 Cascade — Aug 6, 2026 Session Log

## Timeline (CDT)

- **Aug 3:** Telegram 409 cascade. 25 stale gateway processes spawned. Kanban dispatcher lock left behind.
- **Aug 3–6:** Stale gateways running for 3 days consuming ~500MB each.
- **Aug 5 23:30:** dealdesk-watchdog first reports scheduler frozen.
- **Aug 6 00:12–02:10:** dealdesk-watchdog auto-ticks every ~40-80 min. 5 occurrences.
- **Aug 6 00:15–02:25:** Pipeline watchdog reports "gateway BODY still 402" every 15 min. Gateway unhealthy, combined daemon stays down.
- **Aug 6 02:05:** Gateway shutdown — drain timed out with 7 in-flight cron jobs interrupted.
- **Aug 6 02:10:** Gateway restarted by systemd. Telegram connection fails — "bot token already in use (PID 64161)".
- **Aug 6 02:17:** Altair deepnight shift begins.
- **Aug 6 02:19:** DealsDesk posts dream — 3 listings graded, 8.1x aggregate. SearXNG backend flagged as down.
- **Aug 6 02:20:** Watchdog reports 3 issues: DealsDesk schema error (excluded.price), Edina gateway idle, enrichment stalled.
- **Aug 6 02:22:** Telegram retry 6 fails (PID 55803).
- **Aug 6 02:23:** Fallback providers added to altair config: ["kilocode","ollama"].
- **Aug 6 02:23:** Edina gateway fallback config added, restart counter was 12,161.
- **Aug 6 02:24:** 24 stale gateway processes killed. Dispatcher lock removed.
- **Aug 6 02:25:** Edina gateway restarted, now stable.
- **Aug 6 02:27:** Telegram retry 7 fails (PID 33535) — new stale process spawned.
- **Aug 6 02:28:** Lyra routes 22 classified issues. Altair dream written.

## Root Cause Chain

```
DeepSeek API key exhausted (InstantlyClaw.com billing)
  → 402 Payment Required on every LLM API call
  → Gateway unhealthy (pipeline watchdog detects)
  → Cron jobs freeze (can't execute LLM-dependent tasks)
  → fallback_providers was [] — no automatic recovery
  → Edina gateway crashes on every start (DeepSeek is primary provider)
  → systemd Restart=always → 12,161 restarts in 3 days
  → 25 stale gateway processes from Aug 3 still holding Telegram token
  → Telegram reconnect blocked by token conflict
```

## Key Error Messages

### Pipeline Watchdog (every 15 min)
```
gateway BODY still 402: {"error": "HTTP Error 402: Payment Required", "response": ""}
combined daemon running=no, gateway healthy=False
gateway still 402 — combined daemon stays down (parked qwen3.6 tasks safe)
```

### Gateway Log — Telegram Conflict
```
ERROR gateway.platforms.base: [Telegram] Telegram bot token already in use (PID 64161). Stop the other gateway first.
WARNING gateway.run: Gateway started with no connected platforms — 1 platform(s) queued for retry
WARNING gateway.run: No adapter could be created... Gateway will continue for cron job execution.
```

### Gateway Log — Shutdown with Interrupted Cron Jobs
```
WARNING gateway.run: Shutdown (final-cleanup): marked 7 in-flight cron job(s) interrupted
WARNING gateway.run: Gateway drain timed out after 180.0s with 0 active agent(s), 7 in-flight cron job(s)
```

### Cron Ticker
```
Tick error: 'expr'  (repeated 10+ times at 21:24 Aug 5)
```

## Stale Gateway Cleanup Pattern

The 25 stale gateways were ALL `gateway run --replace` WITHOUT `--profile`. They were spawned by the Aug 3 Telegram 409 cascade. Identification:
```bash
ps aux | grep "gateway run --replace" | grep -v "\-\-profile" | grep -v grep
```

Safe to kill all of these — the systemd-managed gateway (PID 1164, with `--profile altair`) is the only one that should exist. Profile-specific Oliabo gateways (`--profile oliabo-*`) are legitimate and should NOT be killed.

## Edina Gateway Restart Loop

Before fix: `sudo journalctl --user -u hermes-gateway-oliabo-edina.service` showed:
```
Scheduled restart job, restart counter is at 12161.
```
After adding fallback: restart counter stopped climbing. Gateway stable.

## Lyra Routing Confirmation

At 02:28, Lyra posted a classified batch to knowledge_bridge:
```
[Lyra C247] service_down(4) | telegram_router_dead(2) | process_dead(2) | 
backlog_warning(6) | hit_rate_low(1) | kpi_critical(3) | 
pipeline_zero_output(3) | kpi_warning(1)
```
This confirms Lyra's Jul 31 routing architecture is working correctly — issues are classified, counted, and routed to specific agents (altair for infrastructure, oliabo-lead for hit_rate).

## What Worked

1. `hermes config set fallback_providers '["kilocode","ollama"]'` — applied successfully, survives restarts
2. Killing stale gateways freed ~4GB RAM and removed Telegram token conflict sources
3. Removing kanban dispatcher lock enabled task dispatch
4. Lyra's issue classification/routing confirmed operational
5. Knowledge bridge messages delivered to DealsDesk, Oliabo Lead, and Lyra

## What Still Needed (as of 02:30)

1. Gateway restart to activate fallback config (must be external — Mavity, system crontab, or manual)
2. Telegram session cache expiry (10-30 min after last stale process killed)
3. SearXNG on Node-Zero — investigation needed (DealsDesk grading blind)
4. Enrichment worker restart (maigret, thatsthem, people_enricher at 0/hr)
5. Oliabo Edina prospecting cycle — 0 leads in 7 days
