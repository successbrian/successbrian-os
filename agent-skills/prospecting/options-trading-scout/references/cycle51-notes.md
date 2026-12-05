# Options Trading Scout — Cycle 51 (Aug 18, 2026)

## Result
**11 net-new prospects inserted** (DB: 956 → 967 options-scout people). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. IDs 238052922–238052932.

**3 secondary emails added** to existing people (same-person second email discovered this cycle):
| Person | Existing ID | Added email |
|--------|-------------|-------------|
| Maxime Beguin | 237033188 | maxime.beguin@edu.devinci.fr |
| Arnav Pande | 237534643 | pandeislit0330@gmail.com |
| Phoenix Ye | 237950886 | lifm0226@gmail.com |

## Strategy: cycle-50 recommended angles (paginated prior pools + fresh angles)
8 search angles (14 requests, 7s throttle), 126 unique repos, 122 cloned (depth 50), 51 candidates → 44 unique → 14 net-new after email dedup → 11 inserted (3 were same-person second emails).

### Angles used
| Angle | total | returned | yield |
|-------|-------|----------|-------|
| `options pricing cpp` p4-8 | 160 | 60 | fresh (C++ pool deep pagination) |
| `black scholes matlab` p2-3 | 29 | 17 | 1 (Kieran Daly) |
| `options chain analysis python` p2-3 | 44 | 24 | 2 (Nikhil Deshpande, Kunal Jangid) |
| `sabr model options python` p2 | 16 | 4 | 0 (already mined) |
| `heston model options cpp` | 4 | 4 | 1 (Dylan Kouame via dupire repo) |
| `options pricing fsharp` | 1 | 1 | 0 (Manik2000 = Marcin Kostrzewa already mined) |
| `options local volatility python` | 15 | 12 | 0 (mostly already mined) |
| `quantlib python options greeks` | 4 | 4 | 1 (Ruinan Lu via LouisLuFin/Finite-Difference) |

## Inserted (11)
Anthony Hall (apexa-antkky@outlook.com), Dylan Kouame, Hammad Ali, Justin Moser, Karan Chandra Dey, Kieran Daly, Kunal Jangid, Ruinan Lu, Nikhil Deshpande, Nishant Kumar, Shreyash Gupta.

## Key findings
- **Email IN() dedup caught 30 of 44 unique candidates** as already in people.emails — confirms the repos were partially mined in prior (partly unrecorded) cycles. Always run email dedup before insert; the skill's "Already in DB" list is unreliable for single-author 0★ repos.
- **3 same-person second emails surfaced** (Maxime Beguin, Arnav Pande, Phoenix Ye): the git config in a repo uses a different email than the one already stored. Rather than create duplicate people, ADD the new email to the existing person via `people.emails` (unique key is (person_id,email), so a second email for the same person is a valid new row). Look up the existing person_id via the known primary_email, then insert the secondary email.
- **Common-name collisions RE-EVALUATED:** cycle-49 skipped "Anthony Hall / Nishant Kumar / Justin Moser" as common-name dups. This cycle found these names belong to FEC political donors (fec_donor_2010/2022, dozens of rows each) — a completely unrelated population. The options traders (apexa-antkky@outlook.com, nishantxum@gmail.com, justin@baysickdesign.com) are distinct individuals with unique emails NOT in people.emails. **Decision: insert them** — the correct test is email-existence, not name-existence. A new email = a new person. The name-collision risk only matters for the (now-avoided) name-lookup-attach-email pattern, not for plain new-person INSERT.
- **`options pricing cpp` deep pagination (p4-8) is the workhorse** — 160-repo pool, most 0★ single-author student/enthusiast repos with personal git configs. Still ~60 repos returned this cycle, high-quality single-author yields.
- **`heston model options cpp` + `quantlib python options greeks` + `options local volatility python` all returned fresh repos** — the non-Python/quant-library frontier is still the richest untapped pool.

## Recommended for Cycle 52
- `options pricing cpp` page 9-13 (160-repo pool, ~half processed).
- `options local volatility python` page 2 (15 repos, p1 only).
- New angles: `finite difference options pricing cpp`, `monte carlo options pricing cpp`, `option pricing library c++`, `local volatility calibration python`, `heston calibration python`, `implied volatility surface cpp`.
- Rotate in `options pricing rust` / `options pricing julia` (not recently touched).
