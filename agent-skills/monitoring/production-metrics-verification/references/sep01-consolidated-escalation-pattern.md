# Sep 1 01:06 — Consolidated Escalation Pattern (11 alerts → 1 message)

## When I used it

`production_reactions.py` fired 11 critical alerts in one cycle. 8 of them shared a single root cause (frozen revenue pipeline + stalled outreach). Without consolidation, Brian's Telegram would receive 8 priority-1 notifications in rapid succession, each naming a different metric but describing the same underlying problem.

## The decision

After running the diagnostic queries (already executed by pre-run), I identified the **meta-pattern**:

> **31-day frozen deal pipeline** — root cause behind all revenue alerts.

Verified facts:
- `dealsdesk.deal_pipeline`: 47 deals, $1,190,234, MAX(updated_at) = 2026-08-01 (31 days ago)
- 0 velocity_events with revenue_usd > 0 in 30 days
- DealsDesk agent rate-limited loop (separately escalated by prior altair outbox)

## What I wrote

**ONE** priority-1 outbox message:

```sql
INSERT INTO public.successbrian_outbox (agent, message_text, priority, created_at)
VALUES ('altair',
  '🚨 CONSOLIDATED PRODUCTION ESCALATION (from cron:production-reactions)

Pattern: **31-day frozen deal pipeline** — root cause behind all revenue alerts.

Verified facts (Sep 1 01:06 UTC):
• dealsdesk.deal_pipeline: 47 active deals, **$1,190,234 total** ...
• 0 velocity_events with revenue_usd>0 in last 30 days
• 0 flips completed (Aug 31)
• DealsDesk agent running but 0 eBay finds for 4+ hours (rate-limited loop)
• MSV throughput 469/hr (target 2708 — 17% — but running, not dead)
• Vera throughput 0 — vera_enricher has been running but task generator idle

Active alerts (11 critical) already escalated individually. This is the **meta-pattern**:

**The deal pipeline has been FROZEN since Aug 1**. Every revenue/flip/deals_sold alert is a downstream symptom of the same stall — nothing is moving from new → negotiating → won.

Recommendations for your review:
1. Investigate dealsdesk-agent stuck state (rate-limit recovery, eBay API, or scheduler)
2. Check why no flip_deals.updated_at since Aug 1
3. Decide: manual restart of dealsdesk-agent vs deeper investigation of state machine
4. Vera task generator: kick tasks queue or restart vera_enricher

All metrics verified against live ecosystem_central DB. Pre-run reactions script has already marked alerts acknowledged. This escalation is for the **pattern**, not individual alerts.',
  1, NOW());
```

## Why this shape

1. **Pattern name in first line** — Brian can scan and decide if he wants full detail
2. **Verified facts with concrete numbers** — no vague "something is wrong"
3. **Reference to existing escalations** — Brian has both his Telegram spam AND the consolidated message; he can ignore the duplicates knowing the root cause is named
4. **Numbered recommendations** — Brian can pick 1 to act on without reading the rest

## When NOT to use this pattern

If the alerts come from genuinely independent systems (e.g., MSV throughput + DeepSeek balance kill-switch + Oliabo outreach closed), they're 3 separate root causes and deserve 3 separate messages. The pattern is for **shared root cause**, not "many alerts at once."

## Anti-pattern to avoid

Don't suppress the engine's per-alert escalations. The engine's escalations + my consolidated message co-exist. Brian gets the meta-message AND can verify the engine is still working (per Pattern 6 / 11 lessons).

## Outbox column reality (verified Sep 1)

`public.successbrian_outbox` columns (8 total):
- id (serial)
- agent (text)
- message_text (text)
- urls (text[])
- priority (int)
- telegram_message_id (int, nullable)
- telegram_chat_id (int, nullable)
- created_at (timestamptz)

**There is no `delivered_at` column** — Pattern 6 fix writes `telegram_chat_id=1116052367` to set delivery target. Don't query `delivered_at IS NOT NULL` (will error).

## Reference

- Pattern 13 in main SKILL.md — when to consolidate vs when to send individually
- Pattern 6 — outbox escalation mechanism that the engine uses
- Pattern 11 — filter mask that can hide acknowledged backlog from view