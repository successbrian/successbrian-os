# Options Trading Scout — Cycle 48 (Aug 17, 2026)

## Result
**15 net-new prospects inserted** (DB: 897 → 912 options-scout people). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. IDs 237798980–237798994. 5 name-dups skipped (cross-source).

## Strategy: 11 search angles, ~405 repos discovered, ~405 cloned (depth-50)
Unauthenticated GitHub search (6.5s throttle, per_page=100), `git clone --depth 50` + `git log --format=%an|%ae`.

### Angles used
| Angle | Result |
|-------|--------|
| `options pricing cpp` (p1-3) | RICH — French ESILV/DeVinci students STILL net-new |
| `black scholes cpp` (p1-2) | RICH — academic frontier |
| `options pricing matlab` (p1-2) | RICH — Heston/FFT academics |
| `options pricing scala` (retry) | 6 repos, 0 net-new (Gerard Basler already DB) |
| `black scholes matlab` | total=None (rate-limited/empty) |
| `options chain analysis python` | total=None |
| `quantlib options pricing` (p1-2) | mostly known |
| `options greeks rust` (p1-2) | mostly known |
| `options pricing julia` | 15 repos, mostly known (cycle 27 pool) |
| `covered call screener python` | 4 repos, saturated |
| `wheel strategy options python` | 11 repos, saturated |

## Inserted (15)
Zihang Pan (berkeley.edu), Arnav Chahal (vanderbilt.edu), Alexandre Brilhante (umontreal.ca), Alvaro Sanchez de Carlos (UAM), Mario Tawfelis, Atanas Delevski, David Miheev, Windsor Tanner, Christian Soltis, Akinola Ayomide, Maxime Farre, Carl Roussel, Syed Musa Ali, Alan Lue, Remi Dai (edu.devinci.fr).

**Strongest:** Zihang Pan (Berkeley, Asian option under Heston), Arnav Chahal (Vanderbilt), Alexandre Brilhante (U Montréal), Alvaro Sanchez de Carlos (UAM, 3★).

## Key findings
- **Full-table name dedup now works** — `SET statement_timeout='15000'; SELECT lower(first_name)||'|'||lower(last_name) FROM people.people WHERE (...)` caught 5 cross-source dups (Kieran Daly, Ryan Kennedy, Louis Simon, Ross Williamson, Billy Leung — all already in people.people from OTHER scout sources with different emails). This is the cycle-34 cross-source dedup working as intended.
- **French ESILV/DeVinci pool is NOT exhausted** — cycle 47's note overstated. Thomas Belleville, Mathilde Destailleur, Chloe Chaufour, Nathan Fleury, Julien Gilles, Francis Tinval, Ambroise Megel, Maxime Beguin all STILL net-new (their edu.devinci.fr emails were never actually inserted). They're in `netnew.json` as reserves.
- **~80 net-new candidates remain un-inserted** in `options_scout_cycle48/netnew.json` — insert next cycle before searching fresh angles.
- **`black scholes matlab` + `options chain analysis python` returned total=None** (rate-limit or query backend quirk) — retry with different phrasing.
- **Name recovery needed careful filtering**: handles like "Ley Now", "Zer Val", "Vithu QFin", "Pl Alazia", "Ly DD" — skipped (handle-only, no clean first+last). "Евгения Аксарина" (Cyrillic) also skipped — transliterate before insert if re-attempted.
- **Corporate/platform emails filtered**: @mathworks.com (Ken Deeley), @alten.com (Alexis Andreani), @rhollc.com (Matthew Jaworski), @pooksoft.com (Jeffrey Varner) — skip (employees, not independent traders).

## Recommended for Cycle 49
- **Drain `netnew.json` reserves first** (~80 candidates) before any new search — zero clone cost.
- Retry `black scholes matlab` + `options chain analysis python` (total=None this cycle).
- `options pricing cpp` page 4+ (159-repo pool, pages 1-3 processed).
- New angles to try: `options greeks cpp`, `variance gamma options python`, `sabr model options python`, `exotic options pricing cpp`.
