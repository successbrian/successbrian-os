# Recovery Path — Cycle #1177 Sep 18 Zero-Prospect

**Confirmed**: 2026-09-18T21:45 CDT. 0/522 verified prospects across ALL 10 sources.
SQL filter correctly applied (NOT empty). Infrastructure healthy. Data quality collapse confirmed.

## Ranked Recovery Options

### 1. Implement `.gov` Name-Fragment Exception (HIGHEST PRIORITY)
**Status**: RECOMMENDED in skill but UNIMPLEMENTED as of Sep 18.
**Impact**: Today's data shows 100% rejection of gov/org domain emails. Government employees with name-matching `.gov`/`.org` emails are legitimate prospects (nurses, inspectors, county workers).
**Implementation**: Add `has_name_fragment()` check in `is_bad_email()` before `.gov` rejection. Pattern documented in skill pitfall ".gov Name-Fragment Exception".
**Expected yield**: 3-8 prospects/cycle from NPI and contractor sources.

### 2. Run Cycle1178 Script
**Status**: Exists at `/home/agents/workspace/scripts/cycle1178_find_apply.py`. Has tighter SQL filter (includes `ymail`, `charter.net`). Last ran Sep 5 — found 6 leads.
**Risk**: Stale script. JUNK_DOMAINS and filter may have diverged.
**Mitigation**: Diff SQL filter and JUNK_DOMAINS against current production cycle1177 script before running.

### 3. Sync JUNK_DOMAINS Across All Three Script Versions
**Status**: Diverged — gotbackup: 59, workspace: 86, scripts: 101 domains (32-domain gap).
**Action**: Sync the most comprehensive list (workspace, 101 domains) to all three locations.
**Locations**: `/home/agents/workspace/cycle1177_find_apply.py`, `/home/agents/workspace/scripts/cycle1177_find_apply.py`, `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py`

### 4. Change Query Strategy
**Option A**: ORDER BY id ASC instead of DESC — samples older records (may have better quality).
**Option B**: Batch-query 200-500 records, run Python validation on all, take first 10 valid.
**Trade-off**: More CPU but avoids contaminated high-ID batches.
