# Arbitrage-Scout Cron Jobs — Broken SQL References (Aug 28 2026)

## The Signal

The `arbitrage-scout` profile has 3 cron jobs (8am, 12pm, 4pm scans) that haven't fired since Jul 11, 2026. The jobs are enabled in `jobs.json` but reference SQL tables that DO NOT EXIST.

## Broken References in Cron Prompts

| Job | Broken Reference | Actual Table |
|-----|-----------------|--------------|
| `arbitrage-8am-scan` | `altair.hardware_prices` | `public.hardware_daily_prices` (stale, last Aug 22) |
| `arbitrage-12pm-scan` | `altair.hardware_prices` | `public.hardware_daily_prices` |
| `arbitrage-4pm-scan` | `altair.hardware_prices` | `public.hardware_daily_prices` |
| All three | `altair.hardware_targets` | Does not exist (check `public.procurement_targets`?) |
| All three | `altair.opportunity_mine` | EXISTS — 124 rows in `altair.opportunity_mine` |

## Schema Reality Check (Aug 28 2026)

```sql
-- altair schema EXISTS
SELECT schema_name FROM information_schema.schemata WHERE schema_name='altair';
-- Returns: altair

-- altair.opportunity_mine EXISTS (124 rows)
SELECT count(*) FROM altair.opportunity_mine;
-- 124

-- altair.hardware_prices DOES NOT EXIST
SELECT count(*) FROM altair.hardware_prices;
-- ERROR: relation "altair.hardware_prices" does not exist

-- altair.hardware_targets DOES NOT EXIST
SELECT count(*) FROM altair.hardware_targets;
-- ERROR: relation "altair.hardware_targets" does not exist

-- Actual pricing data in public.hardware_daily_prices (STALE)
SELECT count(*) FROM public.hardware_daily_prices WHERE discovered_at > NOW() - INTERVAL '24 hours';
-- 0
SELECT max(discovered_at) FROM public.hardware_daily_prices;
-- 2026-08-22 05:08:19.08614-05
```

## Why Jobs Haven't Fired Since Jul 11

The cron jobs are enabled but the arbitrage-scout **gateway is not running** (no process, no systemd service). The cron scheduler for the profile may not be active. The `next_run_at` timestamps in `jobs.json` show Jul 11 dates.

## Fix Options

### Option A: Full Revival
1. Start arbitrage-scout gateway: `hermes --profile arbitrage-scout gateway run` (or systemd)
2. Fix SQL references in all 3 cron job prompts:
   - `altair.hardware_prices` → `public.hardware_daily_prices`
   - `altair.hardware_targets` → `public.procurement_targets` (verify columns) OR remove if obsolete
3. Verify cron scheduler is active for the profile
4. Test-run each job manually

### Option B: Leave Dormant
- Current `deal-alerter` cron (every 2h) already monitors price changes via `deal_alerts` table (13 alerts in 24h)
- Arbitrage-scout was designed for bulk lot detection, not price monitoring
- If bulk arbitrage is not a current priority, leave dormant to avoid noise

## Decision Point for Brian

**Reply "A" or "B" with any notes.**

## Prevention

When creating cron jobs with SQL references:
1. Verify every table/column exists: `psql -d ecosystem_central -c "SELECT 1 FROM schema.table LIMIT 1;"`
2. Use the `references/cron-30-analysis-queries.md` pattern — document verified queries in a reference file, not in the cron prompt
3. Test the SQL in the prompt before enabling the job

## Related

- `cron-30-analysis-queries.md` — documents the pattern of cron prompts having wrong DB/table references
- `cron-missing-scripts-diagnostic.md` — for missing cron entries
- `cron-script-path-mismatch-fix.md` — for script path mismatches