# Script/File Verification Technique

When second_brain entries conflict about which file or script is correct (e.g., underscore vs hyphenated filename), verify against actual disk state.

## Steps

1. **Locate both files** — `find` for the exact names (both underscore and hyphenated variants may exist in the same directory).
2. **Compare metadata** — `ls -la` for modification dates and sizes. The most recently modified file is likely the current canonical version.
3. **Check for `.bak` files** — A backup file may contain the prior canonical version, confirming which name was used before a rename.
4. **Compare headers** — `head -30` on each to see which has more complete/updated docstrings.
5. **Feature-check** — `grep -c` or a Python script to check for specific features (e.g., `--once` flag, `argparse`, `sudo` calls). Boolean checks are more reliable than counting.
6. **Line count** — `wc -l`. A significantly larger file often has more features/completeness.

## Example

Enrichment monitor comparison (Sep 16, 2026):
- `enrichment_service_monitor.py` (underscore, 387 lines, Sep 17): has `--once`, `argparse`, `sudo`, crash-loop detection
- `enrichment-service-monitor.py` (hyphenated, 294 lines, Sep 3): lacks `--once`, `argparse`, `sudo`
- `enrichment_service_monitor.py.bak` (9679 bytes, Sep 3): backup of an earlier underscore version, confirming underscore was the original naming convention

Result: underscore is canonical; hyphenated is a stale pre-update artifact.