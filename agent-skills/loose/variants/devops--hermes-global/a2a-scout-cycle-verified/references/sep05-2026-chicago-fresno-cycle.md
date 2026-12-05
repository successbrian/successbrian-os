# Sep 5, 2026 02:35 UTC — Dual-Agent Parallel Cycle

## Agents
- `oliabo-chicago` (primary) — hijack detected & reclaimed
- `oliabo-fresno` (parallel) — clean cycle, no hijack

## Hijack Recurrence (24th+)
- **oliabo-chicago:** Pre-check found `host=k11-alpha, role=prospector, status=active` — hijack detected → re-registered to `host=alpha, role=scout`
- **oliabo-fresno:** Clean — `host=alpha, role=scout`, no hijack
- **Reclaim-Last Pattern:** Both cycles verified. oliabo-chicago reclaim_held=true (post-cycle host=alpha, role=scout). oliabo-fresno reclaim_held=true. No final reclaim needed.
- Pattern continues to work reliably since Aug 28 (first identified). The k11-alpha/prospector variant re-asserts between cycles on the shared-host cron.

## Hub Status
- 20 known / 20 active agents (up from 19 on Sep 3)
- Server: node-zero-a2a v3.0.0, uptime ~212,448s (~2.4 days)
- All 4 city scouts active on `host=alpha, role=scout` (lowercase normalization complete)
- k11-alpha appears ONLY in the hijack signature on oliabo-chicago

## Pipeline Counts (Direct Query, No JOIN)

| Pipeline | Total | State Breakdown |
|----------|-------|-----------------|
| oliabo_chicago | 913,036 | CA: 911,476 / null: 1,559 / MN: 1 |
| oliabo_fresno | 190,305 | CA: 190,305 (100%) |
| oliabo_atlanta | 907,146 | CA: 907,076 / GA: 53 / null: 16 / TN: 1 |
| olibo_nashville | 937,623 | CA: 937,569 / null: 48+3 / MO: 2 / TN: 1 |

## Fresno Metro Target Metrics (oliabo_fresno)
- Fresno metro (6 cities, CA): 172,212
- Wellness leads: 3,349
- MLM consultants: 35
- High-score prospects (lead_score >= 50): 17,247
- Email coverage: 5,439
- NPI: FULLY SATURATED (0 new across all 7 wellness taxonomies x 6 cities)

## Events Intel
- Dream Big Fresno (Aug 15, 2026): Confirmed in public.oliabo_events, status=announced, 0 registrations
- Joe Morton (COO): Confirmed speaking at Dream Big Fresno only
- Aug 15 same-day competitor: Women's Wellness & Wealth Expo & Retreat (Atlanta, GA)
- Chicago historical event: Oliabo Chicago | Jun 24, 2026 | Chicago, IL
- No new Chicago/IL events since Jun 24
- Post-Aug-15: 20 events, ALL Atlanta/GA-area or virtual. None in Chicago/IL or Fresno/CA.

## Delivery
| Channel | Chicago | Fresno |
|---------|---------|--------|
| A2A message/send -> altair | sent=true, queue | sent=true, queue |
| A2A message/send -> meghan-alpha | sent=true, queue | sent=true, queue |
| agent_reports INSERT | INSERT 0 1 | INSERT 0 1 |

## Parallel Execution Pattern (NEW — Sep 5, 2026)
Both cycles executed as separate scripts written to /tmp/ with unique timestamps, then launched as parallel background terminal processes (background=True). Each script has fully isolated state (separate AGENT, PIPELINE, TS variables). Total wall-clock time approx max(chicago, fresno) instead of sum. Both delivered to the same orchestrator set (altair, meghan-alpha) for consolidated visibility.
