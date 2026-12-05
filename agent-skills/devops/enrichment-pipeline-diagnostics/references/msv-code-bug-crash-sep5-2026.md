# MSV Scraper Code-Bug Crash & Fix (Sep 5, 22:20 CDT)

## Incident Summary

**When**: 2026-09-05, ~22:14–22:34 CDT  
**What**: 10 MSV scraper services crashed due to a Python `TypeError`  
**Root cause**: `_mark_person_verified(person_id)` called without the required `conn` argument in `msv_scraper.py` (line 947) and `msv_scraper_v3.py` (line 926)

## Monitor Run

```
enrichment_service_monitor.py --once
Duration: ~58 seconds (22:20:13 → 22:21:11)
Exit code: 0
Services restarted: 10
```

### Services Restarted

| Service | Crash Time | Monitor Restart | Status |
|---|---|---|---|
| verified-msv-scraper@4 | ~22:14 | 22:20:14 | active + enabled |
| verified-msv-scraper@6 | ~22:14 | 22:20:20 | active + enabled |
| verified-msv-scraper@8 | ~22:14 | 22:20:25 | active + enabled |
| msv-scraper@2 | ~22:14 | 22:20:31 | active + enabled |
| msv-scraper@4 | ~22:14 | 22:20:36 | active + enabled |
| msv-scraper@6 | ~22:14 | 22:20:42 | active + enabled |
| msv-scraper@8 | ~22:14 | 22:20:47 | active + enabled |
| msv-scraper@10 | ~22:14 | 22:20:52 | active + enabled |
| msv-scraper@12 | ~22:14 | 22:20:58 | active + enabled |
| msv-scraper@14 | ~22:14 | 22:21:03 | active + enabled |

### Services NOT restarted (correctly)

- **vera_enricher.service**: inactive — queue empty (0 pending vera_enrich tasks), exited gracefully by design after 5 cycles. Monitor correctly did NOT restart.
- **enrichment-monolith.service**: active
- **msv-firefox@1–8**: all active

## Root Cause Analysis

### The Bug

```python
# Function definition (correct):
def _mark_person_verified(conn, person_id):
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE people.people
            SET msv_result = 'verified',
                msv_date = NOW()
            WHERE id = %s
        """, [person_id])

# Call site in msv_scraper.py line 947 (BUG):
_mark_person_verified(person_id)       # ← missing `conn`

# Call site in verified_msv_scraper.py line 925 (FIXED):
_mark_person_verified(conn, person_id)  # ← correct
```

### Why the Error Message Is Misleading

When `_mark_person_verified(person_id)` is called with a single argument but the function expects `(conn, person_id)`, Python binds `person_id` to the first parameter (`conn`) and raises:

```
TypeError: _mark_person_verified() missing 1 required positional argument: 'person_id'
```

This says `person_id` is missing, but the actual problem is that `conn` was never passed — `person_id` got consumed by the `conn` slot.

### Journal Evidence

```
Sep 05 22:14:19 K11-ALPHA python3[63248]: ❌ Task failed: _mark_person_verified() missing 1 required positional argument: 'person_id'
```

First occurrence in the crash window was at 19:49:19 (same bug, recurring). The pattern:
- `msv_scraper.py` (used by `msv-scraper@*.service`) — **BUG NOT FIXED** at line 947
- `msv_scraper_v3.py` — **BUG NOT FIXED** at line 926
- `verified_msv_scraper.py` (used by `verified-msv-scraper@*.service`) — already fixed at line 925

All three files share the same codebase lineage. The fix was partially applied (verified_msv_scraper.py) but not propagated to the other two variants.

### Secondary Issue: Playwright Browser Instability

```
Sep 05 22:22:33 K11-ALPHA python3[51137]: ⚠️ Browser launch error: server closed the connection unexpectedly
Sep 05 22:22:33 K11-ALPHA python3[51137]: This probably means the server terminated abnormally
Sep 05 22:22:33 K11-ALPHA python3[51137]: , retrying in 5s...
```

Firefox browser contexts crash intermittently under memory pressure. Services handle this with 5s retries and don't crash — this is a secondary issue, not the root cause.

## Fix Applied

### 1. Source Code Fix

```bash
# msv_scraper.py line 947:
_mark_person_verified(person_id)  →  _mark_person_verified(conn, person_id)

# msv_scraper_v3.py line 926:
_mark_person_verified(person_id)  →  _mark_person_verified(conn, person_id)
```

### 2. Clear Stale Bytecode

```bash
rm -f /home/people_enricher/scrapers/msv/__pycache__/msv_scraper.cpython-312.pyc
```

Python will recompile from source on next import if the `.pyc` is missing or stale.

### 3. Restart ALL Affected Services

The monitor only restarted services that were already down. Services that were still running (e.g., msv-scraper@1, @3, @5, @7, @9, @11, @13) were still using the old buggy code. A full batch restart was required:

```bash
# Services @1 and @2 (fast, foreground):
sudo systemctl restart msv-scraper@1.service msv-scraper@2.service

# Services @3-14 (background, ~30s each):
for i in 3 4 5 6 7 8 9 10 11 12 13 14; do
  sudo systemctl restart msv-scraper@$i.service
  sleep 1
done &
```

### 4. Verification

Post-restart journal logs confirmed the fix:

```
--- msv-scraper@4 ---
Sep 05 22:29:06 K11-ALPHA python3[59495]: Browser launched
Sep 05 22:33:12 K11-ALPHA python3[59495]: 🎯 Found 25 profiles on MSV
Sep 05 22:33:47 K11-ALPHA python3[59495]: 🎯 Found 3 profiles on MSV
Sep 05 22:34:12 K11-ALPHA python3[59495]: 🎯 Found 25 profiles on MSV
```

Finding profiles triggers the previously-crashing code path (`result["status"] == "found"` → `_mark_person_verified`). No crashes after the fix.

## Key Takeaways

1. **Monitor auto-restart masks code bugs** — always inspect journal logs after restarts for tracebacks
2. **Fix ALL scraper variants** — not just the one in ExecStart; check `msv_scraper.py`, `msv_scraper_v3.py`, `verified_msv_scraper.py`
3. **Clear `.pyc` cache** after source edits to force recompilation
4. **Restart ALL affected services**, not just the ones that crashed — running services are on old code
5. **Python TypeError messages can be misleading** — "missing argument X" may actually mean "wrong argument was provided earlier in the parameter list"
