# Production Reaction Engine Process Name Fix - August 31, 2026

## Incident Context
During the 04:24 CDT production reaction engine run on August 31, 2026, the system experienced false escalations due to process name mismatches in the auto-recovery functions. The reaction engine was looking for incorrect process names, causing it to report "process not found" even when workers were running but using different executable names.

## Root Cause
The `production_reactions.py` script contained hardcoded process name checks that did not match the actual running processes:

**Incorrect Process Names Being Searched:**
- `msv_lookup` (for MSV lookup throughput alerts)
- `msv_enrich` (for MSV enrichment backlog alerts)
- `vera_enrich` (for Vera enrichment alerts)

**Actual Process Names Running:**
- **MSV lookup/scraping**: `msv_scraper.py`, `verified_msv_scraper.py`
- **MSV enrichment**: `enrichment_worker.py`, `people_enricher.py`
- **Vera enrichment**: `vera_enricher.py`
- **Holehe**: Various `holehe` wrapper scripts
- **Other enrichment**: Various pipeline worker scripts

## Fix Applied
Updated `/home/successbrian/.hermes/scripts/production_reactions.py` with correct process name patterns:

1. **Line 75** (restart_msv_lookup): 
   - Before: `subprocess.run(["pgrep", "-f", "msv_lookup"])`
   - After: `subprocess.run(["pgrep", "-f", "msv_scraper|verified_msv_scraper"])`

2. **Line 98** (restart_msv_enrich):
   - Before: `subprocess.run(["pgrep", "-f", "msv_enrich"])`  
   - After: `subprocess.run(["pgrep", "-f", "enrichment_worker|people_enricher"])`

3. **Line 254** (restart_vera_worker):
   - Before: `subprocess.run(["pgrep", "-f", "vera_enrich"])`
   - After: `subprocess.run(["pgrep", "-f", "vera_enricher"])`

## Verification Post-Fix
After applying the patches, manual verification showed:
- **MSV lookup**: 20+ instances of `msv_scraper.py` and `verified_msv_scraper.py` correctly detected
- **MSV enrichment**: `enrichment_worker.py` (PID 51668) detected as active
- **Vera enrichment**: `vera_enricher.py` (PID 62196) detected as running
- **Holehe**: Multiple instances detected (PIDs 13715, 14200, 45525, 56890, 62196)
- **Enrichment pipeline**: enrichment_worker.py and related processes active

## Impact on Auto-Reactions
The production reaction engine can now properly:
- Detect actual running workers via correct process name patterns
- Send HUP signals to restart genuinely stuck processes  
- Reduce false "process not found" alerts that required manual intervention
- Maintain system health through accurate auto-recovery of stalled workers

## Related Metrics Verified
Concurrent with the fix, these system states were confirmed:
- **Oliabo leads**: 17,755 total (15,302 new, 2,383 processed) - below 50K target
- **Revenue pipeline**: 0 graded, 0 sold, 0 velocity events - escalated to Brian
- **Deal pipeline**: 40 new, 7 negotiating (indicating deal flow but no conversions)
- **Holehe**: 12 email checks completed in last 5 minutes, 0 in queue
- **Vera queue**: 91,607 blocked, 4,115 cancelled, 578,438 completed
- **MSV tasks**: 16 completed in last 5 minutes, 630 in last 24 hours

## Prevention
To prevent similar issues in the future:
1. Process name checks in monitoring scripts should use broad patterns (regex OR) to capture variants
2. Actual process names should be verified in production before hardcoding in monitoring tools
3. Consider using PID files or service status checks instead of pgrep when possible
4. Add process validation to production reaction engine unit tests