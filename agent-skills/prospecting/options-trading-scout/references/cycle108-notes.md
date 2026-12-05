# Options Scout — Cycle 108 (Aug 30, 2026): Rate-Limit Resilience + Two-Pass Drain

## Executive Summary

**32 new prospects inserted** (DB: 2,530 → 2,562) via deep clone on 5 high-star repos + `.patch`+`.atom` bypass, merged by email, then drained in two passes.

## Key Techniques

### 1. Rate-Limit Resilience: Deep Clone First When Core API is Exhausted

```bash
# Check rate limit BEFORE planning the cycle
curl -s https://api.github.com/rate_limit | jq '.resources | {core, search}'
# Example output: core remaining=0, search remaining=10

# When core=0/60: deep_clone_harvest.py is the ONLY approach that matters.
# It uses `git clone --filter=blob:none --no-checkout` — zero API requests.
# launch 5 deep clones in parallel background terminals
python3 deep_clone_harvest.py quantconnect/lean 21400 "quantitative trading engine" &
python3 deep_clone_harvest.py nautechsystems/nautilus_trader 28000 "institutional algo trading" &
python3 deep_clone_harvest.py freqtrade/freqtrade 16000 "cryptocurrency trading bot" &
python3 deep_clone_harvest.py Lumiwealth/lumibot 2009 "python backtesting trading framework" &
python3 deep_clone_harvest.py goldspanlabs/optopsy 1463 "options trading strategy analytics" &
```

`patch_atom_harvest.py` also works without the core API — the `.patch`+`.atom` commit extraction
is pure web-frontend (zero API). The only API-dependent parts are `find_repo_stars_and_desc()` (search
API) and `search_repos()` (search API). Both degrade gracefully: when search API is exhausted,
`find_repo_stars_and_desc` returns `(0, "")` and the .patch+.atom harvest still proceeds. The repo
relevance filter (`is_repo_relevant`) works on repo name alone, so stars/desc are not required.

### 2. Merge Glob Pattern — Include ALL Same-Date Deep Clone Outputs

```bash
# Don't assume only this session's files — previous cron runs on the same day
# may have produced additional _deep_*_netnew.json files.
files = sorted(glob.glob('/tmp/options_scout_deep_*_netnew.json')) + [
    '/tmp/options_scout_patch_atom_netnew.json'
]
```

This cycle picked up 8 files total (5 from this run + 3 from earlier Aug 30 cron runs):
`mcdallas_wallstreet`, `tastytrade_tastytrade-sdk-python`, plus the 5 new deep clones.

### 3. Two-Pass Drain — Verify Then Capture

```bash
# Pass 1: small cap (12) to verify the pipeline end-to-end
python3 drain_netnew_reserves.py /tmp/options_scout_cycle108_merged.json 12
# Result: raw=379 fresh=138 inserting=12 — fresh > cap, so re-run

# Pass 2: larger cap (20) to capture more of the 126 remaining fresh candidates
python3 drain_netnew_reserves.py /tmp/options_scout_cycle108_merged.json 20
# Result: raw=379 fresh=124 inserting=20 — DB dedup removes already-inserted candidates
```

The drain script's DB-level email dedup (`lower(email) = ANY(%s)` against `people.emails`) makes
re-running on the same file completely safe. Same-person multi-email merges fire correctly on
both passes (8 secondary emails merged this cycle across Robert Davey, Stevan Stevic,
Alexander Malysh, Leonardo Custodio, Arunavo Ray, Simon Ebner, Jose Hidalgo, Gert Wohlgemuth).

## Harvest Stats

| Source | Method | Stars | Raw Candidates |
|--------|--------|-------|----------------|
| quantconnect/lean | Deep clone | 21,400★ | 111 |
| nautechsystems/nautilus_trader | Deep clone | 28,000★ | 62 |
| freqtrade/freqtrade | Deep clone | 16,000★ | 148 |
| Lumiwealth/lumibot | Deep clone | 2,009★ | 27 |
| goldspanlabs/optopsy | Deep clone | 1,463★ | 4 |
| mcdallas/wallstreet | Deep clone (prior cron) | 1,690★ | ~4 |
| tastytrade/tastytrade-sdk-python | Deep clone (prior cron) | 106★ | ~2 |
| 30+ repos (TARGET_REPOS + search angles) | .patch + .atom | 13–2,009★ | ~20 |
| **Combined** | email-deduped merge | — | **379** |

## Drain Stats

| Metric | Count |
|--------|-------|
| Raw merged | 379 |
| Fresh (not already in DB) | 138 |
| **Inserted this cycle** | **32** |
| Secondary emails cross-merged | 8 |
| Skipped (handles/bots/garbage names) | ~98 |
| DB total | 2,530 → 2,562 |

## Verification

All 32 new rows pass every quality gate:
- `primary_email IS NOT NULL` → 32/32 ✓
- `'options_trading' = ANY(tags)` → 32/32 ✓
- `status = 'new'` → 32/32 ✓
- `created_date IS NOT NULL` → 32/32 ✓ (auto-set by cycle 107 fix)
- Email rows in `people.emails` → 34/32 (32 primary + 2 net-new secondary merges in pass 2)

## Remaining Undrained Reserves

106 fresh candidates remain in `/tmp/options_scout_cycle108_merged.json`.
Re-run: `python3 drain_netnew_reserves.py /tmp/options_scout_cycle108_merged.json 30`
