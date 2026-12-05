# Deal Desk Daily Sweep — Scripts, Cron, and Quirks

Last updated: 2026-08-11

## Two Scripts, Different Results

There are TWO daily sweep scripts. They produce different numbers because they query different sources.

### `daily_sweep.py` (direct DB) — authoritative
- **Path:** `/home/dealsdesk/daily_sweep.py`
- **Method:** Direct `psql` to `ecosystem_central` via Unix socket (`-h /var/run/postgresql`)
- **Auth:** `PGPASSWORD=GOMTIsgyJ95Nr2C@mqm2fGl9`, user `successbrian`
- **What it queries:** `marketplace_listings`, `sourcing_price_history`, `inv_inventory`
- **Reports to:** meghan-alpha via A2A hub (`http://100.118.196.66:18087`)

### `daily_sweep_report.py` (API-driven) — formatted report
- **Path:** `/home/dealsdesk/daily_sweep_report.py`
- **Method:** API calls to `http://localhost:5050/api/` + A2A hub
- **Output:** Saves formatted markdown to `/home/dealsdesk/memory/YYYY-MM-DD.md`
- **⚠️ Known bug:** Reports `sourcing_price_history: 0` even when the DB has data (119 entries as of Aug 8). The API path doesn't hit `sourcing_price_history` directly.

### Which to use?
- **Use `daily_sweep.py`** when you need accurate numbers (grading, inventory, price history).
- **Use `daily_sweep_report.py`** for the formatted markdown report saved to disk.
- **Run both** for a complete sweep — the DB version gives ground truth, the API version gives the human-readable report.

## Cron Infrastructure

All managed via `hermes cron` (Hermes scheduler, NOT system crontab):

| Job ID | Name | Schedule | Purpose |
|---|---|---|---|
| `a13129ca845c` | dealsdesk-daily-sweep | `0 6 * * *` | Primary daily sweep (script: `/home/dealsdesk/daily_sweep.py`) |
| `04e8439e27d6` | dealsdesk-4hr-sweep | `0 */4 * * *` | 4-hour incremental sweep |
| `786a374bd95f` | dealsdesk-4hr-grader | `0 */4 * * *` | 4-hour grading pass |
| `65b25bc13b1e` | dealsdesk-daily-runner | `0 8 * * *` | Daily runner at 8am |
| `0aa96a7ee3cb` | dealsdesk-cycle | `0 */4 * * *` | 4-hour deal cycle |

System crontab watchdog: `*/30 * * * * HERMES_PROFILE=dealsdesk scheduler_watchdog.sh` — detects frozen scheduler and auto-ticks.

### Symlink
`/home/successbrian/.hermes/scripts/daily_sweep.py` → `/home/dealsdesk/daily_sweep.py` (authoritative DB-driven script)

## Known Quirks & Failure Modes

### sourcing_price_history discrepancy
`daily_sweep_report.py` queries via the DealsDesk API (`localhost:5050`) which doesn't expose `sourcing_price_history` counts. It reports 0 even when the DB has data. **The DB version (`daily_sweep.py`) is authoritative for this metric.**

### Craigslist scraper crashes (job `bd9b4717cb32`)
Pydantic `extra_forbidden` errors on Settings — the config model rejects `db_host`, `db_name`, `db_user`, `db_password`, `db_dsn`, `anythingllm_url`, `anythingllm_api_key`, `anythingllm_workspace`. These are passed in env but not declared in the Settings model.

### Ungraded listings accumulate
As of Aug 8: 753 ungraded listings. The 4-hour grader should catch these but the backlog persists.

### Dead listings bloating DB
14,366 dead listings as of Aug 8. Cleanup job `eb79bbb8bb55` (`cleanup-stale-listings`) runs at 2am — verify it's actually deleting, not just marking.

### Path drift — ALWAYS USE ABSOLUTE PATHS

Hermes cron jobs with relative script paths are **unreliable**. The Hermes runner does not consistently respect the `workdir` field when resolving script paths — it may fall back to resolving relative paths against `/home/agents/workspace/` regardless of the configured workdir. **Always use absolute paths** in the `script` field of any Hermes cron job (e.g., `/home/dealsdesk/daily_sweep.py`, not `daily_sweep.py`).

**Regression history:** Job `a13129ca845c` originally had this problem (relative path `daily_sweep.py` resolved to `/home/agents/workspace/daily_sweep.py`). On Aug 7 it was replaced with `7ea678cb3137` using the correct absolute path. Sometime between Aug 8-10, `7ea678cb3137` was **deleted** and `a13129ca845c` re-activated with the old relative path. Fixed again on Aug 11 by changing the script field to the absolute path `/home/dealsdesk/daily_sweep.py` directly in jobs.json.

**Checklist when a daily sweep cron fails:**
1. Verify the script exists at the path in the job config: `hermes cron list | grep sweep`
2. If the path is relative, fix it to absolute in `~/.hermes/profiles/altair/cron/jobs.json`
3. Verify the symlink: `ls -la ~/.hermes/scripts/daily_sweep.py` → should point to `/home/dealsdesk/daily_sweep.py`
4. Run manually to confirm: `cd /home/dealsdesk && python3 daily_sweep.py`

## Manual Sweep Commands

```bash
# DB-driven sweep (authoritative numbers)
cd /home/dealsdesk && python3 daily_sweep.py

# API-driven sweep (formatted report)
cd /home/dealsdesk && python3 daily_sweep_report.py

# Check cron job status
hermes cron list | grep -i sweep

# Force-run a specific cron job
hermes cron run a13129ca845c
```
