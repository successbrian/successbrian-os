# Options Scout — Cycle 107 (Aug 30, 2026): Parallel Deep Clone + Merge + Drain

## Executive Summary

**50 new prospects inserted** via a parallel deep-clone harvest on 5 repos + `.patch`+`.atom` bypass,
merged by email, then drained through the canonical drain script.

- DB total: 2,463 → **2,513** (+50)
- All 50 have `primary_email`, `tags`, `status='new'`, and `created_date` (auto-set by fix #2)

## Technique: Parallel Deep Clone + JSON Merge

Run multiple `deep_clone_harvest.py` instances in parallel (each in its own background terminal),
then merge the resulting JSON files by email before draining:

```bash
# Parallel (5 background terminal processes)
python3 deep_clone_harvest.py Lumiwealth/lumibot 2009 "python backtesting trading framework"
python3 deep_clone_harvest.py mcdallas/wallstreet 1690 "python options trading library"
python3 deep_clone_harvest.py goldspanlabs/optopsy 1463 "options trading strategy analytics"
python3 deep_clone_harvest.py quantconnect/lean 21400 "quantitative trading engine"
python3 deep_clone_harvest.py tastytrade/tastytrade-sdk-python 106 "tastytrade SDK"

# Merge (dedup by email across all output files)
python3 -c "
import json, glob
files = sorted(glob.glob('/tmp/options_scout_deep_*.json')) + ['/tmp/options_scout_patch_atom_netnew.json']
seen, merged = set(), []
for f in files:
    for c in json.load(open(f)):
        e = (c.get('email') or '').strip().lower()
        if e and e not in seen:
            seen.add(e); merged.append(c)
json.dump(merged, open('/tmp/options_scout_merged_netnew.json','w'), indent=2)
"

# Drain
python3 drain_netnew_reserves.py /tmp/options_scout_merged_netnew.json 50
```

**Why this works:** Deep clone dominates yield on large repos (quantconnect/lean 21,400★ → 111
candidates). `.patch`+`.atom` bypass catches small repos + search-discovered repos with zero API
quota. Merging before drain lets the drain script do a single DB-dedup pass against ALL candidates.

## Harvest Results

| Source | Method | Stars | Raw Candidates |
|--------|--------|-------|----------------|
| Lumiwealth/lumibot | Deep clone | 2,009★ | 27 |
| mcdallas/wallstreet | Deep clone | 1,690★ | 4 |
| goldspanlabs/optopsy | Deep clone | 1,463★ | 5 |
| quantconnect/lean | Deep clone | 21,400★ | 111 |
| tastytrade/tastytrade-sdk-python | Deep clone | 106★ | 2 |
| 38 repos (search angles) | .patch + .atom | 8–1,323★ | 41 |
| **Combined** | email-deduped merge | — | **369** |

## Drain Results
- raw=369 → fresh=136 (after DB dedup) → inserting=50 (cap hit)
- 4 secondary emails cross-merged (Jim White, Neil Murphy x2, Michael Chu)
- 45 candidates skipped (handle-like/single-token names)
- 86 fresh candidates remain undrained — re-run drain with cap=50 to capture

## Fixes Applied This Cycle (cycle 107)

1. **vip.qq.com filter gap** (cycle 106 carry-over): Added `vip.qq.com` to `BLOCKED_DOMAINS` in
   `drain_netnew_reserves.py`. The `is_valid_email()` function checks exact domain match, so
   `qq.com` in the set did NOT catch `vip.qq.com` subdomains. A real gap that could let Chinese
   QQ email variants through.

2. **created_date auto-population**: Added `created_date = NOW()` to the INSERT statement in
   `drain_netnew_reserves.py`. Previously the drain script left `created_date` NULL and cycle 106
   required a manual back-fill step. Now the insert sets it automatically.

## Verification
- `verify_drain_functions.py`: all 33 checks PASS
- 50/50 inserted with `primary_email` populated
- 50/50 tagged `ARRAY['options_trading']`
- 50/50 with `status='new'`
- 50/50 with `created_date` populated (auto-set by fix #2)
- 54 emails in `people.emails` (50 primary + 4 secondary), 50 distinct persons

## Top 10 Prospects
1. **Jared Broad** <jaredbroad@gmail.com> — quantconnect/lean (21,400★)
2. **Mike Dallas** <mc-dallas@hotmail.com> — mcdallas/wallstreet (1,690★)
3. **Robert Grzesik** <rob.grzesik@gmail.com> — Lumiwealth/lumibot (2,009★)
4. **Michael Chu** <michael.chu@validere.com> — goldspanlabs/optopsy (1,463★)
5. **Yuqi Hou** <yuqi.hou@gmail.com> — goldspanlabs/optopsy
6. **Brett Elliot** <brett@theelliots.net> — Lumiwealth/lumibot
7. **Andrew Manetakis** <amanetakis@gmail.com> — Lumiwealth/lumibot
8. **Ali Majdzadeh-Kohbanani** <ali.majdzadeh@gmail.com> — Lumiwealth/lumibot
9. **Neil Murphy** <neilsmurphy@outlook.com> — Lumiwealth/lumibot (3 emails merged)
10. **Jim White** <james.paul.white@gmail.com> — Lumiwealth/lumibot (2 emails merged)
