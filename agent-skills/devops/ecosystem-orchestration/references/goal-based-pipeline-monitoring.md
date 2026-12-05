# Goal-Based Pipeline Monitoring (Top-Down)

**Established Jul 30, 2026** from Brian's Dallas pipeline stall example and the "Can Lyra watch the goals?" question.

## The Shift

| Old Model (Bottom-Up) | New Model (Top-Down) |
|------------------------|---------------------|
| Check every city individually | Check goals — the goal IS the target |
| "Is Dallas being enriched?" | "Dallas goal: 50 leads/week. Currently at 12 on Thursday." |
| New campaign = new blind spot | New campaign = new goal = automatically watched |
| Requires per-city code for every target | Self-scaling — active goals drive monitoring |

## How It Works

1. **Goals carry throughput targets.** "Enrich Dallas leads" is not a goal. "Enrich 200 Dallas leads/day with <5% error rate" is.
2. **Lyra watches goals, not services.** Every 30 min, Lyra queries active goals → checks progress vs target → alerts on pace shortfall.
3. **2-hour staleness ceiling.** Any goal whose pipeline counters haven't moved in 2 hours triggers escalation.
4. **Self-funding.** New campaigns → goals → monitoring targets → stalls caught → Crew 2 fixes → output increases → goals met.

## Dallas Example

Bottom-up: Add Dallas check, Minneapolis check, Chicago check... miss one, it goes unmonitored for weeks.

Top-down: Active goals include "Dallas: 50 leads/week." Lyra checks goal progress. Dallas counter is 0 after 2 days → alert fires. No Dallas-specific code needed.

## Dependency

Requires `pipeline_counters` to be actively ticking (stale since Jul 15, 2026 — needs reactivation). Requires goals to have throughput targets, not just titles.

## Brian's 2-Hour Rule

"I really don't care if things post a heartbeat. A cron job can post a heartbeat. It can post a heartbeat but get stuck processing. We need to know it got stuck and didn't enrich names for 2 hours (max)."

The 2-hour maximum staleness is the hard ceiling. Any pipeline producing zero measurable output for 2 consecutive hours triggers escalation. Heartbeats are noise. Output is the only signal.
