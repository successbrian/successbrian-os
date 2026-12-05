# Sep 1 01:06 — 11-Alert Triage: 31-Day Frozen Deal Pipeline

## What fired

`production_reactions.py` pre-run at 01:06 CT, 11 critical alerts:

```
revenue.revenue_hour           = 0.0  (target 6.8)
revenue.revenue_day            = 0.0  (target 164)
revenue.flips_day              = 0.0  (target 5)
revenue.deals_sold_24h         = 0.0  (target 1)
oliabo_signups.personal_signups_hourly    = 0.0  (target 0.04)
oliabo_signups.personal_signups_daily     = 0.0  (target 1)
oliabo_signups.personal_signups_monthly   = 0.0  (target 30)
oliabo_leads.leads_produced_hour          = 1.0  (target 45)
oliabo_leads.leads_with_email_hour        = 0.0  (target 40)
msv_pipeline.msv_lookup_throughput        = 469  (target 2708)
vera_enricher.vera_throughput             = 0.0  (no target)
```

## Ground-truth triage

| # | Alert | Reported | DB Truth | Verdict |
|---|-------|----------|-----------|---------|
| 1-4 | revenue.* | 0 | `dealsdesk.deal_pipeline` has 47 rows total ($1.19M), **MAX(updated_at) = 2026-08-01 20:00** (31 days ago) | **REAL — pipeline FROZEN** |
| 5-7 | oliabo_signups.* | 0 | `oliabo_pipelines WHERE enrolled_by_user_id=2` = 0 enrollments in 7d, `pipeline_stage` is NULL for all rows | **REAL — outreach gate closed** (separate from revenue stall) |
| 8 | leads_produced_hour | 1 | 219 in last hour (legacy lead_scraper) + people.people from city-profile | **FALSE POSITIVE** — diagnostic checks wrong source, scrapers are fine |
| 9 | leads_with_email_hour | 0 | People.tasks completion via holehe/msv/vera = 0 in last hour, but ecosystem_central.lead_scraper.oliabo_leads (last hour, email IS NOT NULL) = some | **PARTIAL** — task generator idle, but legacy source still flowing |
| 10 | msv_lookup_throughput | 469 | Matches `pipeline_metrics.msv_scraper.throughput` last reading | **REAL — underperformance** (~17% of target) but workers alive |
| 11 | vera_throughput | 0 | `pipeline_metrics.vera_enricher.throughput` = 0, no vera_enricher PID for HUP | **REAL** — task generator idle, not worker death |

## The smoking-gun finding

**Pattern 12 trigger**: `MAX(updated_at)` across `dealsdesk.deal_pipeline` = `2026-08-01 20:00:17-05`. That's **31 days of zero movement** on 47 deals worth $1,190,234.

The reaction engine's diagnostic output claimed:
```
Deal pipeline — graded: 2502, scrapped: 5042, sold: 0
```

Reality:
```
stage         | count | total_amount  | last_touch
new           | 40    | $950,434      | 2026-08-01 20:00:17
negotiating   | 7     | $239,800      | 2026-08-01 20:00:17
```

The diagnostic's numbers (2502 + 5042) don't match reality (47 rows). This is the same family as Pattern 2 (legacy metric table) and Pattern 9 (fixture masking live data), but the consequence is worse — it makes a critical freeze look like a healthy pipeline.

## What the diagnostic miss cost

If we trusted the diagnostic, we'd conclude "2502 graded, 5042 scrapped, pipeline working normally." The 11 alerts would look like flapping noise to escalate. Instead:

- $1.19M in flight value stuck for 31 days
- 0 stage transitions in 31 days
- No agent scheduled to move `new` → `negotiating` → `won`

The fix is NOT in the reaction engine. It's in:
1. **dealsdesk-agent** — is the scheduler alive? (`systemctl status dealsdesk-agent`)
2. **state-transition triggers** — what event source feeds stage updates?
3. **the deals desk itself** — has the pricing/find loop been blocked since Aug 1?

## What I did

1. Ran all 11 reaction engine diagnostic functions (already executed by pre-run).
2. Verified via direct DB queries: 47 deals, $1.19M, MAX(updated_at) = 31 days ago.
3. Wrote a **consolidated priority-1 outbox message** (Pattern 13) describing the meta-pattern, NOT 11 individual escalations.
4. Engine already wrote 3 individual priority-1 escalations (IDs 39589-39591) before I got involved.

## Anti-pattern for next time

When the diagnostic says "graded: N" and reality says "47," NEVER trust the diagnostic's count without checking `MAX(updated_at)`. The diagnostic may be reading a different table, a fixture, or a stale aggregation.

**Verification query that ALWAYS runs first when revenue/flip alerts cluster**:
```sql
SELECT stage, COUNT(*), SUM(amount), MAX(updated_at),
       EXTRACT(DAY FROM NOW() - MAX(updated_at)) AS days_stalled
FROM dealsdesk.deal_pipeline
GROUP BY stage
ORDER BY MAX(updated_at) ASC;
```

If `days_stalled > 7` for ANY stage, the pipeline is frozen and restarting workers won't help. The real fix is the dealsdesk-agent state machine, not worker restart.

## Reference

- Pattern 12 in main SKILL.md — `MAX(updated_at)` as the smoking-gun diagnostic
- Pattern 13 in main SKILL.md — consolidated escalation for shared root cause
- Pattern 7 in main SKILL.md — reaction engine returns False on pipeline-state problems (related but distinct: Pattern 7 is about endless alert loops, Pattern 12 is about trusting misleading diagnostic counts)