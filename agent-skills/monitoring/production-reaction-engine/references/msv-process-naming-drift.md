# MSV Scraper Process Naming Drift

## Problem
`restart_msv_lookup()` in `production_reactions.py` uses `pgrep -f "msv_scraper.py"` but actual running scraper processes use variant names that do NOT match this pattern.

## Observed process names (Sep 17 2026)
- `msv_scraper_v3.py --id=11/6/10/12/13/14/15/16/17/18/19/20/5/7/8` (most common)
- `msv_scraper_firefox.py --id=1/2/3/4/7/8` (Firefox-based variants)

## What `pgrep -f "msv_scraper.py"` actually matches
The literal string `msv_scraper.py` does NOT appear in any of the above command lines. `pgrep -f` with this pattern finds ZERO processes even when the fleet is healthy.

## Correct pgrep patterns
- `pgrep -f "msv_scraper"` — catches both `_v3` and `_firefox` variants
- `pgrep -f "msv_scraper_v3\|msv_scraper_firefox"` — explicit alternation
- `pgrep -f "msv_scraper_v3"` — if targeting only v3 fleet

## Restart function mapping
| Function | pgrep pattern | Matches current processes? |
|----------|--------------|---------------------------|
| `restart_msv_lookup()` | `msv_scraper.py` | **NO** — drift gap |
| `restart_msv_enrich()` | `msv_worker.py` | **YES** — `msv_worker.py --id=N` still running |

## Verification (before running any restart)
```bash
ps aux | grep msv_scraper | grep -v grep  # see actual names
ps aux | grep msv_worker | grep -v grep
# Check elapsed times:
ps -o pid,etime,comm,args -p $(pgrep -f "msv_scraper")  # use broader pattern
```
