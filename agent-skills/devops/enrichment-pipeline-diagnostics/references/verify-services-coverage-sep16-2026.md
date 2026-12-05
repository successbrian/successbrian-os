# verify-services-coverage.py — Sep 16, 2026 Real-World Validation

## Context
`scripts/verify-services-coverage.py` exists to catch drift between deployed `msv-worker@*` systemd units and the monitor's SERVICES list. On Sep 16, 2026, this gap was discovered manually instead of via the script.

## What Happened
- `msv-worker@6-10` were inactive with 0 processes
- They were NOT in the monitor's SERVICES list (only @1-3 monitored)
- The monitor ran cleanly at 09:11 (0 restarts, ~5s) — unaffected by the gap
- Gap was discovered manually ~20 minutes later during investigation
- `verify-services-coverage.py` was NOT run before the monitor run

## Lesson
Even though `verify-services-coverage.py` exists and would catch this gap, it wasn't run proactively. The script must become a standard check:
1. After any worker scaling change (add/remove instances)
2. At minimum once per day during cron delivery sessions
3. After any monitor script update

## Verification Commands
```bash
# Run the coverage check
python3 scripts/verify-services-coverage.py

# Manual cross-check
systemctl list-unit-files --type=service --pattern='msv-worker@*' | grep -o 'msv-worker@[0-9]*' | sort -u
grep -oP 'msv-worker@\d+' /home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py | sort -u
```

## Outcome
- SERVICES list updated from 52 → 57 entries
- All 5 inactive workers restarted
- All 55+ services confirmed active post-fix
