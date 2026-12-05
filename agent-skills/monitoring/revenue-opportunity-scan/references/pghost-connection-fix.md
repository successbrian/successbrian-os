# PGHOST Port Contamination Fix

**Discovered:** Sep 16 2026 midnight revenue scan

## Problem
`$PGHOST` env var was set to `6432` (a dead port from a prior session). All `psql` commands failed with:
```
connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory
```
Real socket: `/var/run/postgresql/.s.PGSQL.5432`

## Impact
Blocked the ENTIRE revenue scan for ~15 minutes until diagnosed. All table queries and KB pushes failed silently.

## Fix
```bash
unset PGHOST
# Then run psql normally, or:
psql -h /var/run/postgresql -p 5432 -U successbrian -d <db>
```

## Prevention
Add `unset PGHOST` as the first step in any scan script. Check `echo $PGHOST` if psql connection errors seem unrelated to the actual issue (wrong port vs wrong DB vs auth).

## Root Cause
Some prior session exported `PGHOST=6432` (possibly from a test or local dev setup). It persists in the shell environment across sessions via the cron profile env.
