# Cron scan + agenda output capture

Use this pattern when a scheduled Huddle job must run both commands and preserve one report artifact.

```bash
ts=$(date +%Y%m%d_%H%M)
today=$(date +%Y-%m-%d)
out=/tmp/huddle_scan_${ts}.txt

: > "$out"
cd /home/successbrian/.hermes/profiles/altair/skills/huddle-management-system/scripts || exit 99

printf '=== HUDDLE SCAN ===\n' >> "$out"
date >> "$out" 2>&1
python3 huddle_management.py scan --interval 4 --iterations 1 >> "$out" 2>&1
scan_status=$?
printf 'SCAN_EXIT=%s\n\n' "$scan_status" >> "$out"

printf '=== DAILY AGENDA ===\n' >> "$out"
date >> "$out" 2>&1
python3 huddle_management.py agenda --date "$today" >> "$out" 2>&1
agenda_status=$?
printf 'AGENDA_EXIT=%s\nOUTPUT_FILE=%s\n' "$agenda_status" "$out" >> "$out"

test -s "$out" || exit 2
if [ "$scan_status" -ne 0 ] || [ "$agenda_status" -ne 0 ]; then exit 1; fi
```

## Verification checklist

- Confirm `out` is an expanded absolute path, not a literal string containing `$(` or `$(date ...)`.
- Confirm the file is nonempty and contains both `=== HUDDLE SCAN ===` and `=== DAILY AGENDA ===`.
- Confirm both exit markers are present and both exit codes are `0`.
- Read the artifact before summarizing it; do not infer contents from the shell exit code.
- Capture `ts` and `today` once so the filename and agenda date remain consistent across midnight.

## Reporting rule

The scan's `Found 0 upgrade potentials` result means no critical infrastructure finding was detected by that scan. Agenda entries marked `high` priority are huddle follow-up work, not automatically critical incidents. When the job contract says to report only critical issues and none were found, return exactly `[SILENT]`; do not promote high-priority agenda items to critical.
