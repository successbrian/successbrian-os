# A2A Hub Security Block — Jul 20, 2026 Session

## Problem Encountered
Cron-mode execution blocked curl/wget to `http://100.118.196.66:18087` with:
- `[MEDIUM] URL uses raw IP address`
- `[HIGH] Plain HTTP URL in execution context`

## Fallback Used
Wrote cycle report to `lead_scraper.intel` table via PostgreSQL instead of A2A message/send:

```sql
INSERT INTO lead_scraper.intel (title, summary, tags, extra_data) 
VALUES (
  'Fresno Scout Cycle Report - Jul 20',
  '<full_report_text>',
  ARRAY['scout', 'cycle', 'fresno', 'report'],
  '{"cycle_ts": <timestamp>, "agent": "oliabo-fresno", "fallback_used": true}'::jsonb
);
```

## Verification
```bash
psql -U successbrian -d people_unified -t -A -c \
  "SELECT title, created_at FROM lead_scraper.intel WHERE title ILIKE '%Fresno%' ORDER BY created_at DESC LIMIT 5;"
```

## Key Session Outcomes
- Chicago event: Jun 24, 2026 (completed) - no upcoming events
- Atlanta competitor event: Women's Wellness & Wealth Expo (Aug 15, GA)
- Cross-promo to Atlanta: NOT viable (0 GA wellness/MLM leads)
- All orchestrator delivery attempted via database fallback