# ~/.pgpass Host-Specific Matching Pitfall (2026-09-02)

## Symptom
Running `psql -h 100.118.53.47 -U dealsdesk -d ecosystem_central` fails with:
```
fe_sendauth: no password supplied
```
Even though `~/.pgpass` exists, has `0600` permissions, and contains a line for `100.118.53.47`.

## Root Cause
`~/.pgpass` requires an **exact host-string match**. The target script (`dealsdesk-canonical-hash/backfill.py`) connects with `host=localhost`, so `~/.pgpass` needs a `localhost` entry. A line for the Tailscale IP alone is not matched when connecting to `localhost`, and vice versa.

## Fix
Add the missing host line to `~/.pgpass`:
```
localhost:***password***ecosystem_central
```
Or, when verifying a script's DB work, use the **same connection string the script uses** (`host=localhost`) rather than substituting a different host.

## Verified
- Script: `backfill.py` uses `DBCONN = "host=localhost dbname=ecosystem_central user=successbrian"`
- `~/.pgpass` had `127.0.0.1` and `100.118.53.47` entries but **no `localhost` entry**
- Adding `localhost` line resolved auth; `chmod 600 ~/.pgpass` was already correct

## Wrapper Log Staleness (same run)
`backfill.log` and `backfill_run_summary.log` are maintained by an external cron wrapper. When executing `backfill.py` directly, those files may still contain the **previous run's output**. Always verify via:
1. Script stdout (`Backfill complete. N listings processed.`)
2. Direct DB queries against `marketplace_listings LEFT JOIN listing_hash_index`
3. `listing_hash_index.parsed_at` activity window

Do **not** rely on wrapper log files as primary verification when running the script directly.
