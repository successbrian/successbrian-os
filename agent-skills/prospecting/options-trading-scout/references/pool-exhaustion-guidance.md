# Pool Exhaustion Guidance for Options Trading Scout

## Overview
This document provides guidance on handling situations where standard prospecting sources for options trading are exhausted, based on observations from cycle 147 (September 4, 2026) and historical patterns.

## Immediate Actions When Sources Appear Exhausted

When you observe `fresh=0 inserting=0` across multiple prospecting attempts:

### 1. Verify Exhaustion
Run both passes of the standard workflow to confirm:
- **Pass A**: `pushed:` window (time-qualified, e.g., `pushed:>2026-08-27T00:00:00Z`)
- **Pass B**: `sort=stars` across core angles (options strategy, covered call, iron condor, options greeks, black scholes, 0dte)

If both show `fresh=0` after draining, the GitHub commit harvesting pool is exhausted.

### 2. Check Supplemental Sources
Before concluding total exhaustion:
- Platform contact pages (tastytrade.com/contact, optionalpha.com/contact)
- Supplementary strategy/ticker angles:
  - options selling, premium selling, cash secured put
  - nifty options, banknifty, spx options
  - dispersion trading, volatility arbitrage, option screener
  - theta decay, covered call etf, risk reversal
  - iron condor spy, credit spread, short strangle
  - put credit spread, call credit spread
- Non-Python language angles (Julia, Rust, TypeScript, C++, Go with options-specific queries)

### 3. Document the State
Record for future reference:
- Timestamp of exhaustion confirmation
- Which specific angles/queries were tested
- Current prospect count: `SELECT COUNT(*) FROM people.people WHERE source='options-scout'`

## Medium-Term Recovery (1-2 Weeks)

### Wait for New Repo Pushes
The primary recovery mechanism is waiting for new options-related repositories to be pushed to GitHub.

### Monitor Supplementary Channels
While waiting, periodically test:
- `pushed:>` window advanced by 3-4 days from last check
- New supplementary angles not yet exhausted in current cycle
- Platform contact pages for updates (note: these yield B2B rather than B2C prospects)

### Prepare for Next Cycle
- Update search angle lists based on what was exhausted
- Verify script functionality and fix any issues
- Pre-warm any required caches or dependencies

## Long-Term Strategy

### Source Diversification
When primary channels refresh, consider allocating effort to:
- 70% GitHub commit harvesting (primary source)
- 20% supplementary strategy/ticker angles
- 10% platform contact pages and experimental sources

### Pattern Tracking
Note historical exhaustion patterns:
- GitHub pools typically stay exhausted for 1-2 weeks
- Platform contact exhaustion timing varies
- Supplementary angles may have different refresh cycles

### Automation Considerations
Consider adding exhaustion detection to cron jobs to automatically:
- Shift focus when primary sources are depleted
- Log exhaustion events for trend analysis
- Notify when recovery is suspected based on time elapsed

## What NOT to Do

### ❌ Avoid Repeatedly Narrowing Windows
When `fresh=0`, repeatedly narrowing the `pushed:` window yields diminishing returns.

### ❌ Avoid Immediate Retries
Do not retry the same search angles immediately - wait for new repository pushes.

### ❌ Avoid False Assumptions
Do not assume corporate emails from exhausted sources represent fresh prospects - they are likely duplicates already in the database.

### ❌ Avoid Wasted Effort
Do not continue harvesting from already-mined repos without first checking `extra_data->>'repo'` to avoid redundant work.

## Historical Context

### Cycle 114 Observations
- After 114 cycles, 93% of candidates were already in DB
- 30 of 31 repos cloned produced zero new candidates
- Only `pushed:`-filtered queries produced results
- Future yield required new repo pushes (1-2 weeks) or new sources

### Cycle 141 Supplementary Angles
When primary angles saturated (core API 0/60), supplementary strategy/ticker angles still yielded fresh candidates:
- dispersion trading → Joongi Lee
- put-credit-spread-agent → Viplove Gujrathi  
- Manual recovery → Pun Homchum

### Cycle 147 Confirmation
- Both `pushed:` (7 candidates) and `sort=stars` (20 candidates) passes showed `fresh=0`
- Standard GitHub search angles fully exhausted
- Platform contact fallback remained viable but requires monitoring

## Related References
- `references/cycle114-notes.md` - Initial pool exhaustion confirmation
- `references/cycle141-notes.md` - Supplementary angle effectiveness
- `references/cycle147-notes.md` - Most recent exhaustion confirmation
- `references/options-scout-cycle-2026-09-03.md` - Techniques used during exhaustion periods

---
*Last updated: 2026-09-04 based on cycle 147 observations*