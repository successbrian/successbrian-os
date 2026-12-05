# Crypto-scout cycle97 — Aug 27, 2026 (03:21 CDT)

## Result
10 fresh leads inserted. DB crypto-scout count 1327 → 1337. Ids 269961912–269961921.

| # | First | Last | Email | Repo | Tags |
|---|-------|------|-------|------|------|
| 1 | Pantelis | Peslis | pespantelis@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 2 | Rajaram | Gaunker | zimbabao@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 3 | Rossen | Krastev | rosen4obg@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 4 | Taeguk | Kwon | xornrbboy@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 5 | Pawan | Dhananjay | pawandhananjay@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 6 | Petra | Donka | donkapetra@gmail.com | 0x-protocol | crypto,defi,0x,GitHub,developer |
| 7 | Savarn | Dontamsetti | sav.dontamsetti@gmail.com | 0x-protocol | crypto,defi,0x,GitHub,developer |
| 8 | Gerardo | Giacomo | gedigi@live.com | aptos-core | crypto,aptos,GitHub,developer |
| 9 | Kayabula | Joseph | alexkayabula@gmail.com | aptos-core | crypto,aptos,GitHub,developer |
| 10 | Maksim | Daunarovich | max.daunarovich@gmail.com | aptos-core | crypto,aptos,GitHub,developer |

## Method
- Reused cycle83 author dumps in `/tmp/cs83_authors/` (no re-clone).
- Fresh dump `/tmp/cs_fresh.txt` showed 110 total: bnb-bsc 47, 0x-protocol 19, aptos-core 37, monero 5, safe-contracts 2.
- Ran live cross-source NAME dedup against full `people.people` (not just crypto-scout cs_names.txt).
- Belt-and-suspenders live EMAIL dedup against `people.emails` for the final 10.

## Key operational learnings
1. **`people.people` has NO `created_at` column.** Verify recent inserts by name-tuple `(first_name,last_name)`, not timestamp. (Hit `ERROR: column p.created_at does not exist` when trying to verify by recency.)
2. **cs_names.txt can go STALE vs live count.** Dump had 1263 names but live crypto-scout count was 1327 — a partial earlier run (ids ~269954xxx: Dominic Gee 269954572, Jessica Lin 269954573, Di Peng 269954530) had inserted AFTER the dump. These names surfaced in the fresh list and were only caught by live name-dedup. Always re-check candidates against live DB, don't trust the dump alone.
3. **Cross-source collisions re-caught this cycle (skip these in future):**
   - fec_donor: Ian Norden, James Kao, Jeffery Walsh, Jessica Lin, Joe Chen, Kim Persson, Stephen Guo
   - msv_relative: Pedro Gomes, Ryan Chow
   - already crypto-scout: Di Peng, Dominic Gee, Jessica Lin

## Remaining pools (estimate)
- bnb-bsc: ~40 clean remain (still richest)
- 0x-protocol: ~15 remain
- aptos-core: ~30 remain
- monero: pseudonym-heavy, ~2 real remain
