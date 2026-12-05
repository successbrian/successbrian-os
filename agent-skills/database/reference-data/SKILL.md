---
name: reference-data
description: "Use when a precise value is needed. Query reference_data."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Reference Data — single source of truth for precise data points

## When to use
- Any time a precise, changeable fact is needed: model base/quant/size, hardware specs, ports, config values, prices, etc.
- Before hard-coding a precise value into a skill, note, script, or reply.
- When you see a hard-coded precise value and want to verify it is current.

## The rule (hard)
Precise data points live in ONE place: `public.reference_data` (key → value). NEVER hard-code
them into multiple skills/files. Reference the KEY and resolve the value at runtime.

The Morpheus 13B→14B bug (Sep 2026) was the lesson: one value was hard-coded in ~20 files and
drifted. Fix it once in the table and every consumer updates.

## Lookup pattern
```sql
SELECT value, unit, source, updated_at
FROM public.reference_data
WHERE key = 'morpheus.base_model';   -- or key LIKE 'morpheus.%'
```
Connection: `psql -h /var/run/postgresql -U successbrian -d altair`

## Schema
| column | purpose |
|---|---|
| key | unique id, namespaced like `morpheus.base_model`, `k11.ram_gb` |
| value | the precise value (string) |
| value_type | string / int / float / list / json |
| unit | B (params), GB, tok/s, etc. |
| category | model-fleet, hardware, config, ... |
| source | where it came from |
| confidence | high / medium / low |
| updated_at | last change |

## Offline resilience
Altair is the ONLY offline-resilient agent (Brian's traveling daily talker). Altair's box runs a
LOCAL replica of `reference_data`; it syncs over Tailscale. Other agents are always-connected and
read the canonical directly. Offline → Altair reads his stale replica; reconnected → re-converges.
`reference_data` is never a remote-only dependency for Altair.

## Migration (ongoing)
Existing skills that hard-code precise values (model sizes, hardware specs) get migrated to key
references over time. When you edit such a skill, replace the literal with a key pointer.
