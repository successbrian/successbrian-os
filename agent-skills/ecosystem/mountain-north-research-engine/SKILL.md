---
name: mountain-north-research-engine
description: MT/ID/WY research — 4x/day, gate/project/task management.
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Mountain North Research Engine

Autonomous orchestration loop for Mountain North (MT/ID/WY) build-out.

## What It Does

Runs 4x/day via cron (6am, 12pm, 6pm, 11pm CT):
- **Gate monitoring**: Oliabo $5k/mo, Le-Vel compliance status
- **Project health**: checks goals 1596/1598/1599, all child projects
- **Idea generation**: based on current gaps and gate status
- **Task creation**: research tasks delegated to worker agents
- **Plan maintenance**: appends status to RURAL-SERVICE-NETWORK.md
- **AnythingLLM**: pushes status docs to workspace 14
- **Project maintenance**: creates tasks for orphaned projects

## Key Files

- `/home/successbrian/scripts/mountain_north/research_engine.py` — the engine
- `/home/agents/workspace/RURAL-SERVICE-NETWORK.md` — plan document
- AnythingLLM workspace 14 (sbos-tools-services)

## Gates Tracked

| Gate | Threshold | Status |
|------|-----------|--------|
| Oliabo $5k/mo | $5,000/month | monitored via money_flow |
| Le-Vel compliance | resign + new sponsor + re-sign + sit-out | manual tracking |

## Goals/Projects Covered

- Goal 1596: Rural Mountain West
- Goal 1598: Rural Service Network — Phase 2
- Goal 1599: Le-Vel / GLP-1 / My Fresh Meals

## Cron

- `58bda4faba01` — Mountain North Research Engine (0 6,12,18,23 * * *)

## Adding New Research Topics

Edit `generate_new_ideas()` in research_engine.py to add new idea categories.

## Web Research Delegation

Web research is NOT done in-cron (SearXNG unreliable). The engine generates tasks, then workers do the actual web research via their normal tools.
