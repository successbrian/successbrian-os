---
name: outbox-monitoring
description: Monitor outbox queues, agent activity, and system health.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Outbox Monitoring

Use when running scheduled ecosystem analysis or monitoring agent activity via the successbrian outbox queue.

## Workflow

1. **Check DB outbox metrics** — query `ecosystem_central.public.successbrian_outbox` (NOT `public.sbostasks` — that's a different, dead table):
   - DealsDesk count in last 24h
   - Meghan count in last 24h
   - Total vs delivered messages (telegram_message_id)
   - Last write timestamp per agent
2. **Check agent activity** — verify each agent's outbox volume is reasonable
3. **Check services** — systemd status of key services (successbrian-svc, gateway services, enrichment services)
4. **Check resources** — disk, memory, load
5. **Fix what's 80%+ certain** — restart only clearly broken services
6. **Push signal, not raw data** — one concise message to Redis queue, questions as separate priority=3 messages

## Key Pitfalls

- **Wrong database**: `successbrian_outbox` lives in `ecosystem_central`, not `altair`. Cross-database references fail — always verify the table location first.
- **Wrong table**: `public.sbostasks` is NOT the live task queue. `successbrian_outbox` is the messaging layer.
- **Misaligned service check**: `enrichment-people.service` doesn't exist — the actual service is `hermes-gateway-enrichment-people.service`.
- **AnythingLLM port**: API responds on port 3000, not 3001.
- **Memory check**: `free -h` shows "free" is low due to cache; use `MemAvailable` or `free -b | grep MemAvailable` for real headroom.
- **Outbox delivery**: check `telegram_message_id IS NOT NULL` — if NULL and old, that's a stuck message.

## Session-Specific Notes

See `references/outbox-monitoring.md` for the verified DB schema, service names, and query patterns.
