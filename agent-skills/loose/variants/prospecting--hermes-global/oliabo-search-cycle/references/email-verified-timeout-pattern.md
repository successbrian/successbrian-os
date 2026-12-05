# Email-Verified Query Timeout Pattern

## Problem

The `email_verified` pipeline query used in all city scout cycles:

```sql
SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_<city>';
```

**Times out (>15s) on pipelines with 300K+ leads.** Observed on 416K Nashville pipeline (Jul 12, C101) — the 15s default timeout in `run_pipeline_sql()` causes the query to return empty, silently dropping the `email_verified` field from the cycle report.

## Root Cause

The `COUNT(DISTINCT ...)` over a JOIN between `people.pipelines` (416K rows) and `people.emails` (large table) requires sequential scans and hash joins. At 400K+ pipeline scale, 15s is insufficient — the query takes ~30-60s depending on system load.

## Fix

Patch the `email_verified` query timeout in the cycle script to 45s:

```python
# In run_pipeline_sql():
timeout_val = 45 if name in ("enrichment_signal", "email_verified") else 15
```

## Affected Scripts

- `oliabo-search-cycle/scripts/nashville/a2a-cycle-runner.py` — umbrella canonical
- `~/.hermes/profiles/<city>/scripts/a2a-cycle-runner.py` — profile-level copies

## Direct Verification

```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A \
  -c "SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl \
      JOIN people.emails e ON e.person_id = pl.person_id \
      WHERE pl.pipeline = 'oliabo_nashville';"
```

Expected: 83,429 for Nashville (takes ~30-60s).

## Prevention

When creating a new city scout cycle script, default `email_verified` timeout to 45s, not 15s. The sub-15s assumption was valid for <100K pipelines but breaks at scale. All three active city pipelines (Nashville 416K, Atlanta 420K, Chicago 360K) exceed this threshold.
