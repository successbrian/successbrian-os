---
name: sbos-financial-analysis
description: SBOS financial report analysis and cross-referencing.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Unified Financial Analysis

Use when processing SBOS unified financial reports or daily market briefs. Ingests generated market data, cross-references ecosystem state, and produces actionable intelligence with decision flags.

## Trigger

- Unified financial report or daily market brief generated (cron or manual)
- Brian asks for market analysis, portfolio status, or financial health check
- Recurring: every cron cycle after `unified-financial-report-YYYY-MM-DD.md` is written

## Pre-Flight (MANDATORY — before analyzing the report)

Check highest-signal sources FIRST, in order:

1. **A2A alerts** — read `~/.a2a-alert` and `~/A2A-INBOX.md` FIRST. These contain critical infrastructure status (DeepSeek depleted, Lyra frozen, gateway restarts) that supersede market data. After reading: clear both files.
2. **Knowledge bridge** — query `public.knowledge_bridge WHERE target IN ('altair','all') AND created_at > NOW() - INTERVAL '2 hour'` for active blockers (API 403s, pipeline stalls, agent issues).
3. **A2A inbox** — check for other agent reports that affect financial context (Meghan, Lyra, Vera status).

THEN proceed to analyze the financial report. Infrastructure blockers may change what market data means (e.g. DeepSeek depleted = no analysis capacity regardless of market).

## Analysis Workflow

After pre-flight, process the report in this order:

1. **Read the report** (`here-now/financial/unified-financial-report-YYYY-MM-DD.md` or daily brief)
2. **Extract market data** — prices, % moves, sentiment, trending coins, strategy status
3. **Cross-reference with ecosystem state** — revenue pipeline status, content queue, enrichment pipeline, prospecting channels
4. **Identify critical issues** — anything with `REQUIRES BRIAN DECISION` or dead systems >24h
5. **Write findings** to all 4 targets (see below)
6. **Produce actionable summary** — ≤3 critical items needing Brian + status of ongoing items

### Writes (MANDATORY — every session)

| Target | Table | Content |
|--------|-------|---------|
| Session dream | `public.agent_dreams` | What was analyzed, key findings, decisions needed |
| Fleet awareness | `public.knowledge_bridge` (target='all') | Critical issues + financial summary for other agents |
| Verified facts | `public.second_brain` | Any new verified states (API status, infrastructure changes) |
| Daily log | `memory/YYYY-MM-DD.md` | Financial findings + issue updates |

## Key Patterns

### DeepSeek Balance Drift
- (Retired 2026-12-05: DeepSeek balance tracking — the lane is removed; there is no balance to quote.)
- Always verify via A2A alert (Mavity watchdog) or the Sonic health endpoint (`curl -s http://127.0.0.1:11439/health`). (Was a DeepSeek balance check; that lane was removed 2026-12-05.)
- When balance hits $0, API returns 401 and all deep-think cycles block. This is a P1 infrastructure issue.

### Vera Gemini Worker 403 Pattern
- If Vera reports 0 tasks completed with 5000 quota remaining: the block is at GCP IAM/billing level, NOT quota.
- Diagnose: check `generativelanguage.googleapis.com` 403 in knowledge_bridge.
- Impact: ecosystem-wide grounded search is DOWN. Needs GCP investigation (API key, billing, IAM).
- Quota resets Oct 1 / Sep 1 — but the fix is at GCP level, not waiting for quota.

### Strong Market + Dead Portfolio
- When crypto is up 5%+ across major coins but portfolio shows 0 trades: strategies are in testing phase, no real capital deployed.
- Portfolio diversity penalty stays empty until real deposits exist.
- Don't over-index on market movements until strategies move from `testing` to `active`.

## Pitfalls

- **Don't skip pre-flight for market data.** Infrastructure issues (DeepSeek depleted, Vera down) are higher-signal than market movements for ecosystem health.
- **Don't write stale balance figures.** SOUL.md and memory both drift.
- **Don't analyze market without checking A2A alerts first.** A2A alerts may contain critical decisions Brian needs to make that supersede financial analysis.
- **Portfolio reports without deposits are hypothetical.** Flag `portfolio_diversity_penalty` status — if empty, no real money is at risk.
- **Duplicate writes.** Agent dreams and knowledge_bridge may overlap — dreams are session-specific, bridge is fleet-wide. Both required.

## Verification

After completing analysis, confirm:
- [ ] A2A alert files cleared after reading
- [ ] Agent dream written with decision flags
- [ ] Knowledge bridge entry pushed (target='all')
- [ ] Second brain entries written for any new verified states
- [ ] Daily log updated
- [ ] Report file exists and is complete

## Reference Queries

Standard DB queries and A2A alert patterns for this workflow: see `references/cross-reference-queries.md`
