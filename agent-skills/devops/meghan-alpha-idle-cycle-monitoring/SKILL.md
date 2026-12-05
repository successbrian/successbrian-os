---
name: meghan-alpha-idle-cycle-monitoring
description: "Detect when meghan-alpha is cycling with zero decisions."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# meghan-alpha Idle Cycle Monitoring Pattern

## Detection Query (run when meghan-alpha seems quiet)

```sql
SELECT 
  COUNT(*) FILTER (WHERE message_text ILIKE '%DECISION%' OR message_text ILIKE '%DIRECTIVE%') as decision_count,
  COUNT(*) FILTER (WHERE message_text ILIKE '%no immediate%' OR message_text ILIKE '%no incoming%') as noop_count,
  COUNT(*) as total,
  COUNT(DISTINCT left(message_text, 50)) as unique_patterns
FROM public.successbrian_outbox 
WHERE agent='meghan-alpha' AND created_at >= NOW() - INTERVAL '1 hour';
```

## Red Flag: Idle Loop Pattern

- **Total > 10/hr** but **decision_count ≈ 0**
- **unique_patterns ≤ 3** (repeating same 2-3 templates)
- **noop_count > 80%** of total

Interpretation: Agent is running cycles but finding nothing to decide. Scenarios: (1) Market quiet → legitimate idle, (2) Input pipeline stalled → check knowledge_bridge, (3) Agent stuck in loop → flag as question for Brian.

## Naming Pitfall: meghan vs meghan-alpha

The fleet has TWO Meghan agents — they are NOT the same:
- **meghan-alpha**: Active cycling agent producing decision cycles. This is the one to monitor.
- **meghan**: Legacy agent. Stale — last activity hours/days ago. Process sleeping. NOT the active agent.

Detection queries must use agent='meghan-alpha', not agent='meghan'. Querying meghan shows near-zero activity even when meghan-alpha is cycling normally, causing false alarms. The idle-cycle monitoring pattern only applies to meghan-alpha.

Confirmed idle pattern observed Sep 16 18:32 CDT: 520 messages in 6h, 0 decisions, empty intel queue — triggers red flag.

## What to Report to Brian

If red flag triggers: "meghan-alpha ran N cycles in the last hour with ~0 decisions out of M total outputs. Distinct patterns: K (repeating template cycle). Investigating whether market is quiet or agent is stuck."

## Monitoring Frequency

Check once per :30 heartbeat cycle. Two consecutive hours of idle pattern → escalate as question for Brian.
