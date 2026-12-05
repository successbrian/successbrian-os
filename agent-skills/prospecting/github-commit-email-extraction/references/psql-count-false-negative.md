# psql Count Check False Negative (Sep 18, 2026)

When checking email existence via `psql -t -A -c "SELECT COUNT(*)..."` in cron, a transient connection drop can cause psql to return `-1` instead of `0`. Treating `-1` as "exists" skips genuine NEW prospects.

**Real instance**: Kamal Shah (shahdullaev@gmail.com) was missed because `email_exists()` returned -1. The check `if count > 0` treated -1 as error and skipped.

**Fix**: Verify psql returns valid non-negative integer. In Python: `if not str(count).isdigit() or int(count) < 0: retry`. In shell: `echo "$count" | grep -qE '^[0-9]+$'` before using the value.

**Do NOT** rely on -1 meaning error silently. Always log unexpected values.
