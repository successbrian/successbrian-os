# Cron DB-Only Logging Verification (Sep 17, 2026)

## Problem
DB-only logging fixes applied to `generate_crontab()` (dynamic generator) do NOT cover cron entries in the **static Linux user crontab** (`crontab -l`). Static entries can drift back to file redirects independently.

## Example Finding (Sep 17, 2026 session)
`grade_infra_local.py` cron entry in user crontab had `>> /home/successbrian/.hermes/profiles/dealsdesk/logs/grade_infra_local.log 2>&1` — a file redirect violating DB-only policy — while `generate_crontab()` was already clean.

## Verification Rule
After ANY DB-only logging fix, verify ALL THREE:
1. Dynamic generator: `grep -c ">>" <generator_script>` → 0
2. Static crontab: `crontab -l | grep ">>"` → no matches
3. Stray log files: `ls <log_dir>/` → empty

## Fix for Static Crontab
If static entries have file redirects:
```bash
crontab -l | sed 's| >> .*||' | crontab -
rm -f <log_dir>/*.log
```
