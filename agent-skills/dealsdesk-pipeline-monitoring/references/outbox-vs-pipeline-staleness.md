# Outbox Activity vs Pipeline Staleness (Re-Broadcast Trap)

**Date:** Sep 17, 2026  
**Session:** :30 Ecosystem Analysis  

## Problem

The DealsDesk outbox (`public.successbrian_outbox` where `agent='dealsdesk'`) can show high volume of entries in the last 24 hours, but the actual pipeline table (`public.deal_pipeline`) may have 0 new entries — including 0 from specific platforms like eBay.

This creates a **false positive**: the agent appears active (outbox is busy) but the pipeline is actually stalled (no new data being stored).

## Root Cause: Re-Broadcast Pattern

The outbox messages are often **re-broadcasts of the same stale listings**. For example, the Oculink Aurora Mini PC listing appears at 00:00, 04:00, 08:00, 12:00, 16:00, and 20:00 — every 4 hours. The agent is NOT finding new deals; it's echoing the same 2-5 listings repeatedly.

This happens when:
- The eBay scraper hits daily quota exhaustion (errorId 2001) and stops finding new inventory
- The agent's "snipe" alert system fires repeatedly on cached/seen listings
- The grader cron has stopped grading new finds (rate-limited or crashed)

## Detection Technique

Always cross-check outbox activity against actual DB writes:

```sql
-- Outbox volume (may be high, misleading)
SELECT COUNT(*) FROM public.successbrian_outbox 
WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';

-- Actual pipeline writes (the truth)
SELECT source_platform, COUNT(*), MAX(created_at) 
FROM public.deal_pipeline 
WHERE created_at >= NOW() - INTERVAL '24 hours' 
GROUP BY source_platform;

-- Last pipeline write timestamp (staleness check)
SELECT MAX(created_at) AS last_write FROM public.deal_pipeline;
SELECT MAX(created_at) AS last_ebay_write FROM public.deal_pipeline WHERE source_platform='eBay';

-- marketplace_listings freshness (source health)
SELECT MAX(created_at) AS last_sourcing_write FROM public.marketplace_listings;
```

## Case Study (Sep 17, 2026)

**Outbox signal:** 14 outbox entries in 24h — appeared healthy  
**Pipeline truth:** 0 new eBay entries in 24h, 9 in 7 days, last at Sep 14 (3 days stale)  
**Root cause:** Agent (Cycle #132) finding 0 new legitimate deals — only dropdown scam detections

**Conclusion:** Pipeline was stalled. The 14 outbox entries were re-broadcasts of cached Oculink listings, not new finds.

## Column Name Pitfalls

- `successbrian_outbox` has NO `type` column — use `message_text`
- `deal_pipeline` uses `source_platform` (not `source`) — case-sensitive values: 'eBay' vs 'ebay' vs 'ebay_typo_sniper'
- `deal_pipeline` does NOT have `source` column (query will fail, not return 0 rows)

## Prevention

Add a staleness check to the daily monitoring routine:
1. Compare outbox count vs deal_pipeline count for the SAME window
2. If outbox > 5 AND deal_pipeline = 0 for a given platform → ALERT (re-broadcast trap)
3. Always check `MAX(created_at)` per `source_platform` to detect stale writes
