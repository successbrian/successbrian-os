# That's Them Slow Scraper Watchdog — Sep 19 2026

## Check Summary
- **Process**: `thatsthem_slow_scraper.py --immediate` on Alpha
- **PID**: 34532 (running, daemonized, PPID=1)
- **Uptime**: Sep 17 15:04 CDT → Sep 19 07:02 CDT (~40h)
- **State**: S (sleeping), 0 CPU time (expected for 1/min loop)
- **Errors**: 0 since start
- **Last log**: 07:01:23 CDT (~1 min after check)
- **Pending leads found**: 0 (since Sep 8 — entire lifetime)
- **Log size**: 7,654 lines, 390KB

## Ghost PID Observed
`pgrep -f thatsthem_slow_scraper` returned PIDs 34532 and 37830. PID 37830 did not appear in `ps aux` or `ps -p` — transient match. Verified 34532 via `ps -p`.

## Zero Node
Zero unreachable from cron SSH shell. Per standing order: no staggering needed (different public IPs, both run 1 req/min simultaneously).

## DB Auth Note
Direct `psql` from cron env returned DB_UNAVAILABLE. Use `su - successbrian -c "psql ..."` or set PG* vars explicitly.

## Related
- Prior instance PID 15862 ran Sep 8–17 (~10 days), 5,976 no-lead cycles, 0 errors.
- Log: `/home/successbrian/thatsthem_alpha.log`
- Script: `/home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py`
