# Velocity Instrumentation Adoption Gap (Aug 8, 2026)

## Status: DEPLOYED BUT UNUSED

The velocity instrumentation system was built as Saturday Deliberation Tasks 8/9 output (Jul 18, 2026) and fully deployed:
- `velocity_events` table in ecosystem_central — 72 total events
- `velocity_metrics` table — weekly aggregates computed by cron
- `velocity_alerts` table — 13 unacknowledged alerts
- `velocity_emitter.py` — 15+ emit functions, zero agent imports
- 4 cron jobs registered and running

## The Gap

**Week of Jul 6:** Real data across all 5 streams (72 events total)
- Real Estate: $13,500 from 1 flip
- Content: $533 from 4 conversions
- Affiliate: $477 from 7 conversions
- Marketplace: -$125 from 2 flips (LOSS)
- Training: $0.38 from 6 payouts

**Last event emitted:** Jul 19, 2026

**Week of Jul 27:** ALL ZEROS across all 5 streams. No agent has emitted a velocity event in 3 weeks.

**13 unacknowledged velocity alerts** since Jul 19:
- marketplace: negative profit per deal (CRITICAL: -$62 to -$87)
- affiliate/content/training: spurious buy_score_pass_rate warnings (schema bug — these streams don't have buy scores)

## Root Cause

The velocity system was built as infrastructure but no agent integration mandate was enforced. The integration test (`velocity_integration_test.py`) passed with sample data, but zero production agents import `from velocity_emitter import ...`.

Each agent's shift script needs:
```python
from velocity_emitter import emit_*  # appropriate emitters for that agent's stream
```
And calls at pipeline milestones (grading complete, deal acquired, content published, etc.).

## Fix

1. Mandate velocity_emitter imports in all agent pipeline scripts by Monday Aug 10
2. Add a daily revenue query that returns zero (which IS data — it shows the system is broken)
3. 3-line Telegram report: revenue yesterday, pipeline health, blockers
4. Don't build more infrastructure until adoption is proven
