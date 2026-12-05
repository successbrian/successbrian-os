# Options Trading Scout — Cycle 52 (Aug 19, 2026)

## Result
**30 net-new prospects inserted** (DB: 967 → 997 options-scout people). IDs 238245329–238245364 (gaps = shared sequence). All tagged `options_trading`, source `options-scout`, status `new`, `primary_email` + `people.emails` row populated.

## Strategy: cycle-51 recommended angles (fresh non-Python/quant-library frontier)
9 search angles, 172 unique repos, 172 cloned (depth 50), 168 unique candidate emails → 67 curated candidates (full name + personal email) → 37 already-in-DB (email dedup) → **30 net-new inserted**.

### Angles used
| Angle | total | returned | notes |
|-------|-------|----------|-------|
| `options pricing rust` | 62 | 30 | fresh — richest (Simeon Neisler, Andrei Kuminov, Shubhankar Agrawal) |
| `finite difference options pricing` | 214 | 30 | fresh academic pool (Laurent Lanteigne, Jacob Roth, Mingsen Wang) |
| `monte carlo options pricing cpp` | 60 | 30 | fresh C++ pool |
| `option pricing library c++` | 70 | 30 | fresh |
| `heston calibration python` | 45 | 30 | fresh (Purujit Aggarwal, Florian Ngo, Manuel Ponzi) |
| `options pricing julia` | 15 | 15 | mostly already-mined (cycle 27) |
| `local volatility calibration python` | 8 | 8 | mostly already-mined |
| `implied volatility surface cpp` | 5 | 5 | already-mined (cycle 14) |
| `options local volatility python` p2 | 15 | 0 | empty (only 15 total) |

## Key findings
- **Non-Python frontier still the richest pool.** Rust/Julia/C++/finite-difference/heston-calibration angles all yielded fresh repos. Python options-repo pool is fully saturated.
- **30 net-new in one cycle = highest single-cycle yield since cycle 46 (38).** The compiled-language + academic angle rotation is the workhorse.
- **ESILV/DeVinci student pool (edu.devinci.fr) re-surfaced** via `LucasSt04/Cpp_Option_Pricer` + `MaximeFARRE/options-pricing-cpp` (Axel Portier, Francis Tinval, Chloe Chaufour, Mathilde Destailleur, Maxime Farre) — these are the SAME students cycle 47-49 mined, so email dedup caught most; only 2 were net-new (the rest already in DB).
- **Email IN() dedup caught 37 of 67 curated** — confirms deep cross-cycle overlap on these repos. Always run email dedup before insert.

## ⚠️ CRITICAL PITFALL DISCOVERED (RETURNING id + psql -t command tag pollution)
**`psql -c "INSERT ... RETURNING id"` with `-t -A` returns the id AND the command-status tag `INSERT 0 1`.** The stdout is literally `238245329\nINSERT 0 1` — `-t` (tuples-only) suppresses headers/row-count footer but NOT the command-status tag. So `pid = stdout.strip()` = `"238245329\nINSERT 0 1"`, which then breaks the follow-up `INSERT INTO people.emails VALUES ({pid},...)` (invalid integer). Result: people.people rows inserted correctly (with primary_email) but people.emails rows SILENTLY failed.

**Fix:** extract the FIRST line only: `pid = out.strip().splitlines()[0]` (or `.split()[0]`). ALWAYS verify emails landed with `SELECT count(*) FROM people.emails WHERE person_id BETWEEN <min> AND <max>` after a batch insert.

## Recommended for Cycle 53
- `finite difference options pricing` page 2+ (214-repo pool, only p1 done).
- `monte carlo options pricing cpp` page 2+ (60-repo pool).
- `option pricing library c++` page 2+ (70-repo pool).
- `heston calibration python` page 2+ (45-repo pool).
- New angles: `options pricing golang`, `options pricing scala`, `black scholes pde python`, `stochastic volatility model cpp`, `volatility surface python`.
