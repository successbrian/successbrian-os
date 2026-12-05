# Sep 2 2026 03:50 CT Production Reaction Run

## Pre-Run Script Data Was Wrong
Pre-run reported:
- 640,848 leads with email + 237 created in last hour
- oliabo pipeline has multiple stages

Live DB verification:
- `lead_scraper.oliabo_leads`: **0 new leads in 24h** (last entry Aug 30 08:08)
- `oliabo_pipelines`: **only 10 `closed_won` rows, 0 new stages**
- `people_unified.people`: 4,500+ oliabo-tagged leads/hr (current primary feed)

**Rule**: Pre-run "total ever" counts (e.g., 640,848) are NOT recent production rates. Always query `created_at > NOW() - INTERVAL '1 hour'` for actual flow.

## Actions Taken
1. Restarted failed MSV scrapers (10, 11, 12) via systemd — all came back active
2. Fresno MSV feed ran — created 42,181 tasks in `people.tasks`
3. Verified Vera process alive (PID 56543, 8min elapsed) — queue empty, healthy idle
4. Verified oliabo-lead gateway active

## Systemic Blockers Requiring Human Intervention

### 1. MSV Source-Level 403 Block
- `menstoppingviolence.org` returns **403** to every request (proxy + direct)
- ALL 20 MSV scrapers depend on this single source
- `people.tasks`: 0 `msv_lookup` completions in last hour despite 17,719 pending tasks
- `pipeline_throughput.hourly_actual_last1h = 0` for msv_lookup
- **Cannot be fixed from infrastructure layer.** Need alternative source or site unblock.

**Distinction from other MSV blocks**:
- Proxy down: curl returns `000`
- Cloudflare throttling: partial 403/429, some pages load
- Site-level 403: every request blocked at target domain, proxy irrelevant

### 2. Oliabo Pipeline Completely Stagnant
- `oliabo_pipelines`: 10 `closed_won` only, 0 new stages
- `oliabo_edina_leads`: 0 new leads in 24h
- TOOLSHARE intel: 235 Oliabo leads missing emails; oliabo-night critical at 70/83 without emails
- No dedicated lead-scraper cron exists (only oliabo-chicago a2a-poll)
- Revenue floor ($150+/transaction) unreachable without live pipeline

### 3. Revenue/Deal Pipeline Stagnant
- `deal_pipeline`: 2,503 GRADED, 5,042 SCRAPPED, 0 sold
- `velocity_events`: 0 in last 24h, 0 in last 7 days
- No deal transitions, no flips, no velocity events

## True Alert State (Verified Live)
| Metric | Current | Target | Age |
|--------|---------|--------|-----|
| oliabo monthly signups | 0 | 30 | 15h+ |
| oliabo daily signups | 0 | 1 | 15h+ |
| MSV lookup throughput | 472/hr | 2,708/hr | 15h+ |
| vera_throughput | 0 | 100 | 15h+ (queue empty) |
| revenue_hour | 0 | $6.85 | 15h+ |
| deals_sold_24h | 0 | 1 | 15h+ |
| emails_sent_hour | 11 | 100 | 15h+ |

55 total unresolved alerts, 49 past 60-min escalation threshold.

## Outbox State
- 12 altair outbox messages in last 2 hours
- 2 explicit escalations sent at 03:13 (duplicate)
- Holding further outbox messages until Brian acknowledges or state changes
