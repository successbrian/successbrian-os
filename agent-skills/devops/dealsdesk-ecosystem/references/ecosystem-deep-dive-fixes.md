# Ecosystem Deep Dive Fixes — 11 Issues

## 🔴 CRITICAL

### 1. vendor_enrichment.py queries non-existent table `vendor_profiles`

**Problem:** Line 593 does `SELECT * FROM vendor_profiles ORDER BY reliability_score DESC` but `vendor_profiles` doesn't exist. Actual table is `vendor_reputation_score`. `vendor_scorecard` uses `overall_score` not `reliability_score`.

**Fix:** Change `vendor_profiles` → `vendor_reputation_score` and `reliability_score` → `overall_score`.

**Verification:**
```bash
grep -rn "vendor_profiles\|reliability_score" /home/dealsdesk/
# Should show zero results after the fix
psql -U successbrian -d ecosystem_central -c "\dt vendor_*"
```

### 2. jawa.gg scraper — raw_listing is a string instead of a dict

**Problem:** Line 203 of jawa_gg_scraper.py, `raw_listing.get("title", "")` fails because raw_listing is a string. Root cause: `json.loads(m)` at line 1886 returns strings for some matches.

**Fix:** Add type checking before `.get()`:
```python
if isinstance(raw_listing, str):
    try:
        raw_listing = json.loads(raw_listing)
    except (json.JSONDecodeError, TypeError):
        LOG.error("Cannot parse raw_listing as dict: %s", raw_listing[:100])
        continue
```

### 3. dealsdesk-agent.service crashed once (NRestarts=1)

**Fix:** Check journalctl for crash reason, add health check, ensure PID lock prevents duplicates.

## 🟡 MEDIUM

### 4. price-intel-scanner.service FAILED (exit code 2)

**Problem:** Script missing or has import errors. No journal entries.

**Fix:** Verify script exists, check imports, run manually, restart service.

### 5. nightly-pipeline-log.service FAILED (exit code 1)

**Fix:** Same approach as Issue 4.

### 6. JSON parse error in vendor discovery

**Problem:** "Extra data: line 2 column 1 (char 101)" — concatenated JSON objects at line 1886.

**Fix:** Add try/except around `json.loads(m)` with fallback to extract first valid JSON object.

### 7. price_alerts have empty alert_type

**Fix:** Populate alert_type on INSERT. Values: `dip` (>-15%), `surge` (>+20%), `threshold`, `new_listing`.

## 🟢 LOW

### 8. datetime.utcnow() deprecation

**Fix:** Replace with `datetime.now(timezone.utc)`.

### 9. platform_price_history has only 4 rows

**Fix:** Check cron schedule, ensure tracker records all platforms.

### 10. deal_pipeline has only 13 rows

**Fix:** Check scraper schedule, add more vendor sources, lower deal threshold.

### 11. vendor_discovery has only 2 rows

**Fix:** Check vendor discovery cron frequency, add more sources.

## Execution Order

1. Fix vendor_profiles table name (critical)
2. Fix jawa_gg_scraper JSON parsing (critical)
3. Investigate dealsdesk-agent crash (critical)
4. Fix price-intel-scanner (medium)
5. Fix nightly-pipeline-log (medium)
6. Fix JSON parse error (medium)
7. Populate alert_type (medium)
8. Fix datetime deprecation (low)
9. Fix sparse price history (low)
10. Fix low deal volume (low)
11. Fix sparse vendor discovery (low)