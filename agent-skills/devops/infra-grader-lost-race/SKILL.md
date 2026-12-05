---
name: infra-grader-lost-race
description: Graded 0 items from local grader means 24/7 agent is active.
version: 1.0.0
author: Altair
tags: [infra, grader, lost_race, dealsdesk, monitoring]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Infra Grader Lost Race Behavior

## Trigger
You see the output `Graded 0 items` when running the local infra grader:
```bash
python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
```

## Explanation
The local grader (`grade_infra_local.py`) is designed to avoid duplicate work. When the 24/7 DealsDesk agent (`dealsdesk-agent.service`) is active, it will often report "Graded 0 items" because all pending infra_sourcing items have already been processed by the centralized agent. This is a healthy "lost_race" outcome, not a failure.

## Verification Steps
0. **Check grading_queue status distribution (PRIMARY — most authoritative)**:
   ```sql
   SELECT status, COUNT(*) FROM grading_queue GROUP BY status;
   ```
   **0 pending** = healthy idle, all infra_sourcing work already processed. 24/7 agent (or last cron run) handled the backlog. Not a lost-race, not a failure.
   **Pending items exist but 0 graded** = investigate — engine stalled, SearXNG returning no price data, or grader lost race without processing. Check `searxng_search()` in grader returned None (fallback to price×1.4) vs valid market value before escalating.
1. **Check the 24/7 agent status**:
   ```bash
   ps aux | grep dealsdesk_agent | grep -v grep
   ```
   Look for an active process (e.g., `/usr/bin/python3 /home/dealsdesk/dealsdesk_agent.py`).

2. **Review recent grading results**:
   ```bash
   psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "SELECT COUNT(*), MAX(graded_at) FROM grading_results WHERE graded_at > NOW() - INTERVAL '6 hours';"
   ```
   If count > 0, the 24/7 agent has been grading.

3. **Check monitoring logs for "lost_race" reason**:
   ```bash
   psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "SELECT payload->>'reason' FROM system_operations_log WHERE subsystem = 'infra_grader_cron' AND action_type = 'grade_infra_local' ORDER BY timestamp DESC LIMIT 1;"
   ```
   Expect to see `"lost_race"` or similar.

## Pitfall
- **Do not** interpret "Graded 0 items" as a sign that the grader is broken or that there is no work to do.
- **Do not** restart the local grader or its cron job unnecessarily; the 24/7 agent is handling the workload.
- **Only** investigate if the 24/7 agent is down *and* the grading queue shows pending items that are not being processed.
- **Do not** assume 0 graded items always means lost-race to the 24/7 agent. A second common cause is **SearXNG result volatility**: the Bing engine (`engines=bing` parameter in `searxng_search`) returns domain-irrelevant results on some cycles (e.g., Tesla car company results when querying "Tesla T4 GPU"). The grader extracts prices via regex from result content; irrelevant results yield no prices, triggering the `price × 1.4` fallback. That fallback often produces a discount below the tier threshold (e.g., 28.5% < 25% Steal minimum), so items get skipped instead of graded. **Resolution: re-run the grader** — SearXNG results vary by cycle and the next run may return valid market comps.
- **Do not** conclude the grading pipeline is stalled when the queue shows pending items and the grader says 0. Before escalating, verify SearXNG returned actual price data by checking whether the `searxng_search()` function in `grade_infra_local.py` returned `None` (fallback triggered) vs a valid market value.
- **SearXNG fallback does NOT guarantee a skip.** When SearXNG returns 0 prices, the `price × 1.4` fallback triggers. For items with no "no ram"/"no ssd"/"no os" in the title, the `calculate_salvage()` function adds a +25 base bonus, which can push the discount ABOVE the tier threshold (e.g., Xeon E5-2697 V2 at $28.99 → fallback $40.59 + $25 salvage = $65.59 → 55.8% discount = **Insane**). If the grader reported "Graded 0 items" despite fallback producing a valid tier, check for: (a) transient DB lock from `infra_sourcing_engine.py`, (b) silent exception swallowed by the loop, (c) SearXNG timeout >15s causing an uncaught exception. **Re-run the grader** — the second attempt may succeed. See `references/infra-grader-session-2026-09-20.md` for a concrete example.
- **Items with `status='excluded'` in `marketplace_listings` were filtered by the `trigger_exclude_listing` DB trigger, NOT by the grader.** These listings never entered the grading pipeline. Do not investigate the grader for these — investigate the trigger/listing ingestion path instead. Verify with `\d marketplace_listings` and check trigger definitions.

## Related
- See `references/infra-grader-session-2026-09-17.md` for session diagnostics: queue status breakdown (473 graded / 90 skipped / 3 done / 0 pending), 4 orphaned test listings from July 19, and verified SearXNG health.
- See `references/infra-grader-session-2026-09-18.md` for the latest session diagnostics: 573 infra_sourcing listings (569 graded, 4 excluded by trigger), 0 pending, 0 new inventory in 6h.
- The `dealsdesk-ecosystem` skill covers the broader Infrastructure-Driven Sourcing Pipeline.

---