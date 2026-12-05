# Outreach Monitor — 2026-09-20 Session

## Script
`/home/successbrian/scripts/sbos_outreach_monitor.py` — reads `successbrian_os.outreach_campaign_registry` + `successbrian_os.outreach_daily_metrics` + `successbrian_os.outreach_sends` from `ecosystem_central` DB.

## Results (2026-09-20)
All 4 campaigns STALLED — zero sends for 24+ hours.

| Campaign | ID | Yesterday Sends | Target | Opens | Clicks | Confirms | Health |
|----------|----|------|--------|-------|--------|----------|--------|
| oliabo-edina | 1 | 0 | 450 | 0 | 0 | 0 | STALLED |
| gotbackup | 2 | 0 | 50 | 0 | 0 | 0 | STALLED |
| trafficstreemz | 3 | 0 | 900 | 0 | 0 | 0 | STALLED |
| drjerryzoom | 4 | 0 | 900 | 0 | 0 | 0 | STALLED |

## DB Write
`successbrian_os.outreach_daily_metrics` upserted 4 rows for 2026-09-20 (campaign_id 1-4, all zeros).

## Root Cause Investigation Needed
- Are outreach cron jobs actually firing?
- Are campaigns paused/suspended?
- Is there a deliverability/queue block?

## Campaign IDs are INTEGER
`successbrian_os.outreach_campaign_registry` uses integer IDs (1-4), NOT campaign_key strings. Campaign keys are: `oliabo-edina`, `gotbackup`, `trafficstreemz`, `drjerryzoom`.

## Health Logic
```python
if status != "active":
    health = "PAUSED"
elif sends_yest == 0 and sends_today == 0:
    health = "STALLED"
elif target_sends > 0 and sends_yest < target_sends * 0.5:
    health = "UNDER_TARGET"
```

## Related
- Revenue pipeline at $0 MRR (Sep 18) — outreach collapse compounds this
- 2,300 total contacts with no engagement
- Ecosystem #1 blocker alongside dead revenue pipeline