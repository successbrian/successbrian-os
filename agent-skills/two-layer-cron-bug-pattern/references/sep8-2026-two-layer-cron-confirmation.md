# Sep 8 2026 - Two-Layer Cron Bug Pattern Confirmation & Ecosystem Analysis

## Session Summary
Current-hour ecosystem analysis confirmed and expanded the two-layer cron bug pattern to three layers.

## Key Findings

### 1. Three-Layer Cron Bug Pattern Confirmed
- **Layer 1 (Scheduler)**: Scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm)
- **Layer 2 (Execution)**: Followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking)
- **Layer 3 (Dependency Health - NEW)**: External dependency failures that render healthy services producing zero output
  - DeepSeek negative balance (−$0.35) = hard stop for ALL DeepSeek-funded enrichment
  - eBay API 429 rate limiting = 0 new finds/24h despite cron running every 6h

### 2. DeepSeek Hard Stop Confirmed
- Balance NEGATIVE (−$0.35 @ 22:40 UTC Sep 4) — confirmed hard stop, not a forecast
- `is_available=false` halts enrichment, not a forecast
- Balance-check fix DEPLOYED: `scripts/check-deepseek-balance.sh` corrected config path
- ALL DeepSeek-funded enrichment halts at negative balance

### 3. Service Health ≠ Data Produced (Critical Insight)
Two clear examples from this session:
- **DealsDesk DL360 snipe**: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h (Layer 2: external API rate limit)
- **Vera enrichment**: 0 outbox msgs/24h despite Playwright running (Layer 3: DeepSeek negative balance hard stop)
- Both demonstrate that "service healthy" ≠ "data produced"; always verify dependency health alongside cron/scheduler health

### 4. Mastodon Prospecting Validated
- 10 real EVOO prospects confirmed via federated search
- Only working B2B channel out of multiple tested
- Replicate across professional verticals

### 5. Infrastructure Improvements
- Disk: 73% free (484G, improved from 89% AM)
- Load: 19.63 (down from 54.84)
- /tmp ~129G unaccounted — investigate cleanup

### 6. Data Quality Issues
- 115 people records from scout sources have NULL occupation blocking targeted enrichment routing — add NOT NULL + default 'unknown' at ingestion
- 10 stale leads (>3d in new/empty status) need triage: bump/reassign/mark-cold
- 1,155 Oliabo leads missing emails — Vera enrichment backlog is single biggest revenue unblock

### 7. Production Tracker Alerts
- 3 new critical alerts fired when metrics fell below threshold:
  - oliabo_leads.leads_with_email_hour
  - vera_enricher.vera_throughput  
  - email_engagement.email_engagement_hour
- Deduplication prevents alert flooding by checking existing unacknowledged unresolved alerts before creating new rows
- DeepSeek hard stop interaction: vera_enricher.vera_throughput 0.0/100.0 due to −$0.35 balance, not service failure — demonstrates Layer 3 alongside Layers 1 & 2

### 8. Key Infrastructure Wins
- retired `train_altair_brain` (Jul) — freed ~80 CPU load + ~17GB RAM, biggest resource release this year
- SearXNG HN Algolia deployed — build_pricer match rate 6.4%→29.0%
- idx_people_created_date verified Index Only Scan — query acceleration on people_unified.people

## Verification Commands
```bash
# Two-layer cron verification (includes Layer 3)
bash /home/successbrian/.hermes/profiles/altair/skills/two-layer-cron-bug-pattern/scripts/two-layer-cron-verify.sh

# DeepSeek balance (manual)
# Login at platform.deepseek.com/account

# Vera Enricher status
systemctl status vera_enricher

# DealsDesk eBay rate limit check
grep -i "429" /home/dealsdesk/logs/*.log | tail -10

# That's Them pending leads
psql -h 127.0.0.1 -U memory_writer -d people_unified -c "
SELECT COUNT(*) FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
  AND p.primary_email IS NULL
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
  AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
  AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%thatsthem_scraped%')
"
```

## Action Items
1. Manual DeepSeek top-up at platform.deepseek.com/account (Brian only)
2. After top-up: restart vera_enricher and MSV pipeline
3. Disable That's Them watchdog cron (paused anyway) — marginal utility confirmed
4. Verify fallback chain live on affected profiles
5. Add NOT NULL + default 'unknown' for occupation at ingestion
6. Draft campaign_orchestrator spec (from today's huddles)