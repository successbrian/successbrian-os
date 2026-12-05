# That's Them Slow Scraper — Stall Investigation (Sep 20, 2026)

## Session Context
Cron job task: verify the `thatsthem_slow_scraper` process on Alpha (K11-ALPHA). If not running, restart with:
```bash
nohup python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
```

## Findings
- **Process status**: PID `34532` running `python3 .../thatsthem_slow_scraper.py --immediate`
- **Uptime**: ~2 days, 6h 27m (started Sep 18 ~15:04 CDT)
- **Log**: `/home/successbrian/thatsthem_alpha.log` — 8,283 lines, last entry 04:00:15 CDT
- **Root cause**: Scraper is healthy but stuck in an idle loop — "No pending leads found. Sleeping 60s..." since startup (15:04:37 Sep 18)
- **Sources targeted**: `tracey_biller:hawaii`, `tracey_biller:hot_list`, `tracey_biller:nutrition_networkers`
- **Database check**: `people.prospect_scores` table does NOT exist in `altair` DB; lead data lives in `people_unified` (e.g., `lead_scraper.oliabo_leads`, `people.lead`, `public._atlanta_fresno_leads`). The Tracey Biller-specific sources are not being populated.
- **Conclusion**: Scraper is alive but **starved** — upstream data pipeline feeding the Tracey Biller sources is empty/stalled. Restarting alone won't fix; must fix source population.

## Verification Commands
```bash
pgrep -f thatsthem_slow_scraper
ps -p <PID> -o pid,etime,cmd
tail -n 20 /home/successbrian/thatsthem_alpha.log
psql -U successbrian -d people_unified -c "SELECT source, COUNT(*) FROM lead_scraper.oliabo_leads WHERE source LIKE '%tracey%' OR source LIKE '%thatsthem%' GROUP BY source;"
```

## Recovery Steps
1. Restart scraper to reset state
2. Verify upstream feed pipelines (`oliabo_daily_scheduler.py`, SearXNG/DDG harvest) are producing new leads
3. Fix permissions/data-flow issues (e.g., msv_queue access)
4. Monitor for activity after restart
