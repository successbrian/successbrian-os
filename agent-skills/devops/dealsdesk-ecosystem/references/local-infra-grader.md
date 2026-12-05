# Local Infrastructure Grader (grade_infra_local.py)

## Overview
The local infrastructure grader runs every 6 hours via Hermes cron to grade infrastructure-sourced items that may have been missed by the 24/7 DealsDesk agent.

## How It Works

### Target Selection
- Queries `grading_queue` for items with `status = 'pending'`
- Joins with `marketplace_listings` to filter by `scraped_via` in (`'infra_sourcing'`, `'manual_infra_sourcing'`)

### Hardware Filtering
- Skips items whose titles don't contain hardware indicators:
  - CPU/processor: xeon, epyc, ryzen 9/7, i7-/i9-, t4, tesla t4/pg600/tesla
  - GPU: rtx 4070, rtx a2000/a4000/3090, x79/x99/c602/c606/c612
  - Server: dl380/dl360/r730/r740/r630/r640/r730xd/r740xd/r630xd
  - Networking: x540-t2/x550-t2/connectx-3/connectx-4/mcx354/mcx412
  - Memory: ddr3 ecc/ddr4 ecc/1600r/12800r/pc3-12800
  - Storage: nvme/samsung 980/990/wd black/sn850/970 evo/980 pro
  - PSU: 80+ gold/platinum/1200w/1000w/redundant psu
  - SFF: firebat/bosgame/gmktec/minisforum/7940hs/8945hs/5800h/5700u

### Market Value Calculation
1. **Primary Method**: Uses local SearXNG (Docker on port 8891) with Bing engine
   - Search query: first 60 characters of title
   - Extracts all dollar amounts ($XX,XXX format) from results
   - Filters to realistic range ($5-$50,000)
   - Returns average of found prices
2. **Fallback**: If SearXNG returns no results, uses `price * 1.4`
3. **Salvage Adjustments**: Applies bonuses/penalties based on title keywords:
   - +25 base bonus
   - +50: no hdd/ssd/storage
   - +50: no os/no operating system
   - +75: no ram
   - -25: no power supply/needs psu
   - -25: no cpu/no processor
   - -200: bent pins/cpu pins
   - -500: broken + (motherboard/board)
   - -100: cracked/damaged
   - -300: for parts/parts only/not working
   - -200: barebone/chassis only/case only
   - +50: no drives + (server/workstation)

### Tier Assignment
Based on discount percentage from market value:
- Insane: ≥40% discount
- Steal: ≥25% discount  
- Excellent Deal: ≥20% discount
- Deal: ≥10% discount
- Skipped: <10% discount (updates queue status to 'skipped')

### Race Condition with 24/7 Agent
- The 24/7 `dealsdesk-agent.service` processes grading queue items continuously
- When healthy, it processes infra_sourcing items before the 6-hour local grader runs
- "Graded 0 items" is normal output indicating the 24/7 agent is functioning properly
- The local grader serves as a safety net for when the 24/7 agent falls behind or misses items
- System log shows: `"reason": "lost_race", "details": "grading_queue has 0 pending infra items; all X infra_sourcing items already graded by 24/7 agent"`

### Tier Naming Difference
- Local grader uses: Insane, Steal, Excellent Deal, Deal
- Main agent/deal_hunter uses: SNATCH, STEAL, EXCELLENT_DEAL, GREAT_DEAL, GOOD_DEAL, DEAL, MARGINAL, DROPPED, REJECTED

## Cron Integration
- Managed via Hermes profile cron (not Linux crontab)
- Configured in `/home/successbrian/.hermes/profiles/dealsdesk/cron/jobs.json`
- Typically executes at 0 */6 * * * (every 6 hours)
- References: `python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py`