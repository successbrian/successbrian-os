# Production Reaction Ground-Truth Diagnostic — Aug 31, 2026

The `production_reactions.py` cron fires alerts whose diagnostic output is misleading. This file is the verified-correct version of every claim it makes, captured during the 05:13 Aug 31 run when 8 critical alerts fired and the script's diagnosis was wrong on all 8.

## Headline Finding

The reaction script (`~/.hermes/scripts/production_reactions.py`) queries tables/schemas that **don't exist or are wrong** for ~50% of its diagnostic output. Because PostgreSQL returns 0 (or stale cached rows) for missing-table references instead of throwing, the script reports plausible-but-fake numbers and escalates a fictional state to Brian.

The alert HEADLINE (current vs target) is correct — that's from `production_alerts` and trustworthy. The diagnosis is what's broken.

## Wrong references → correct references

| What the script checks | What the script queries | What it should query |
|------------------------|--------------------------|----------------------|
| `oliabo_leads.leads_produced_hour` | `SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour'` (DB: ecosystem_central) | `SELECT COUNT(*) FROM public.oliabo_leads WHERE discovered_at > NOW() - INTERVAL '1 hour'` (DB: people_unified) |
| `oliabo_leads.leads_with_email_hour` | queries people.pipelines with non-existent columns | `SELECT COUNT(*) FROM public.oliabo_leads WHERE discovered_at > NOW() - INTERVAL '1 hour' AND email IS NOT NULL AND email != ''` |
| `msv_pipeline.msv_lookup_throughput` | `pgrep -f msv_lookup` then `kill -HUP` | Real workers: `msv_scraper.py`, `msv_scraper_firefox.py`, `verified_msv_scraper.py` |
| `revenue.revenue_*` | `SELECT count(*) FROM deal_pipeline WHERE status='GRADED'` etc. (table doesn't exist) | `public.flip_deals` (DB: ecosystem_central), `public.flip_sales` |
| `revenue.deals_sold_24h` | queries velocity_events (table doesn't exist) | `SELECT COUNT(*) FROM public.flip_sales WHERE sold_at > NOW() - INTERVAL '24 hours'` |

## Real state at the 05:13 Aug 31 alert run (verified, hard queries)

```sql
-- People inflow (the SUPPLY side)
SELECT source, COUNT(*) as cnt_24h, MAX(created_date)
FROM people.people WHERE created_date > NOW() - INTERVAL '24 hours'
GROUP BY source ORDER BY cnt_24h DESC;
--  people_discovery_swarm | 74602
--  chicago_search        |  7709
--  nashville_search      |  1829
--  atlanta_search        |  1112
--  forex-scout           |   458
--  scout_routing         |   407
--  options-scout         |   177
--  TOTAL ~87K/day, healthy

-- Oliabo leads (the LEAD-PRODUCTION side — script claims this is "410/hr")
SELECT COUNT(*) as last_1h, COUNT(*) FILTER (WHERE email IS NOT NULL) as with_email_1h,
       MAX(discovered_at) as latest
FROM public.oliabo_leads WHERE discovered_at > NOW() - INTERVAL '24 hours';
--  last_1h: 0; with_email_1h: 0; latest: 2026-08-22 02:54:46 (9 days stale)

-- MSV queue (the ENRICHMENT side — 50K stale, no feeder running)
SELECT status, COUNT(*), MAX(created_at), MAX(claimed_at)
FROM public.msv_queue GROUP BY status;
--  pending:   41666 (last created: 2026-06-22 01:43:12 — 70+ days ago)
--  claimed:      54 (last claimed: 2026-06-22 09:19:37)
--  completed:  8280

-- MSV workers (the WORKER side — script "restarts" the wrong binary)
ps -eo pid,pcpu,etime,args --sort=-pcpu | grep -E 'msv_scraper|verified_msv_scraper' | head -20
--  41 processes running, ALL at 0.0-0.8% CPU. Etime 3+ hours. Idle because queue empty.

-- Revenue pipeline (the MONEY side — script's GRADED/SCRAPPED/SOLD don't exist)
SELECT deal_tier, COUNT(*), MAX(date_found) FROM public.flip_deals GROUP BY deal_tier;
--  A: 2 (Aug 6); C: 1 (Aug 6). Total: 3, flipped: 0.

SELECT COUNT(*) as sales_7d, SUM(revenue) as rev_7d, MAX(sold_at)
FROM public.flip_sales WHERE sold_at > NOW() - INTERVAL '7 days';
--  sales_7d: 0; rev_7d: NULL; last_sale: 2026-08-07 20:20:27

-- campassorbit_revenue
SELECT COUNT(*), MAX(recorded_at), SUM(total_revenue)
FROM public.campassorbit_revenue WHERE recorded_at > NOW() - INTERVAL '30 days';
--  0 rows, $0

-- System load (sanity check)
uptime
--  load average: 21.50, 26.63, 29.81  ← high BECAUSE 41 idle workers, not because of work
```

## Root cause map (NOT worker restarts)

| Alert | Root cause | Restart won't help because |
|-------|------------|----------------------------|
| `leads_produced_hour` = 0 | Oliabo scrapers offline since Aug 22 | Restart needs a feeder/script that doesn't exist; check DeepSeek balance or scraper deployment |
| `leads_with_email_hour` = 0 | Same as above (no leads in) | Tied to leads_produced_hour — fix the source |
| `msv_lookup_throughput` = 316/2708 | Queue empty since June 22; people→msv_queue feeder broken | Restarting idle workers does nothing — they need a queue to consume |
| `revenue.revenue_hour` = $0 | flip_sales has 1 sale in August, 0 in last 7d | Restarting workers that don't exist can't fix dead downstream |
| `revenue.flips_day` = 0/5 | flip_deals pipeline dead since Aug 6 | No downstream actor writing to flip_deals |
| `revenue.deals_sold_24h` = 0/1 | Same as revenue_hour | Same as above |
| `revenue.revenue_day` = $0/$164 | Same as revenue_hour | Same as above |

## Recommended fix sequence (when Brian authorizes)

1. **Kill the 41 idle MSV workers** — they consume ~80GB RAM and generate load 21.5. `pkill -f msv_scraper.py; pkill -f msv_scraper_firefox.py; pkill -f verified_msv_scraper.py`
2. **Restore the people→msv_queue feeder** — script that does `INSERT INTO public.msv_queue (person_id, first_name, last_name, city, state, priority) SELECT id, first_name, last_name, city, state, 5 FROM people.people WHERE created_date > NOW() - INTERVAL '1 hour' AND id NOT IN (SELECT person_id FROM public.msv_queue WHERE status='completed') LIMIT 1000` on a 15-min cron
3. **Diagnose Oliabo scraper offline** — `journalctl -u oliabo-* --since '7 days ago' | grep -i error | tail -50`; likely DeepSeek balance or scraper binary update needed
4. **Diagnose DealsDesk flip_deals pipeline** — `SELECT * FROM ecosystem_central.public.flip_sourcing_engine_state` (if exists); identify which agent should be writing to flip_deals and is silent
5. **PATCH `production_reactions.py`** to query correct schemas so future alert escalations don't lie

## How to verify BEFORE escalating to Brian

Always run this 4-query sequence before sending any production-reaction escalation. If the script's claimed numbers don't match ground truth within ±20%, abort the auto-fix and report the script-vs-reality delta to Brian instead.

```bash
# Bundle into /home/successbrian/scripts/production_reactions_groundtruth.sh (todo: write)
```

See also: `references/cron-30-aug31-session-findings.md` §7 — the find→flip gap analysis confirmed the same systemic condition from a different angle at 02:31.