# Socrata STR / licensing board scrape — 08/26/2026 run results

Runner: `general_scout_licensing_str_scrape_0826.py` (`/home/successbrian/scripts/`)

## Datasets scraped (5 Socrata sources, paginated `$limit=1000` + `$offset`)

| Dataset | Endpoint | Email field | Name field | Row cap | Raw leads | Net-new inserted |
|---|---|---|---|---|---|---|
| Texas Notary Public Commissions | data.texas.gov/gmd3-bnrd | email_address | first_name + last_name | 5,000 | 3,898 | 0 (all dupes) |
| Illinois Asbestos Contractors | data.illinois.gov/kt5u-9dcu | email | contractor_name | 2,000 | 97 | 0 |
| Oregon Notary Public Directory | data.oregon.gov/m934-wp3t | email_address | name_as_shown_on_your_notary | 2,000 | 159 | 0 |
| New Orleans STR Licenses | data.nola.gov/2ei9-wqw2 | operator_email | owner | 2,000 | 1,159 | 0 |
| New Orleans STR Permit Applications | data.nola.gov/en36-xvxg | contact_email | contact_name | 5,000 | 3,868 | **572** |

## Key findings

- **New Orleans STR Permit Applications (`en36-xvxg`) is the highest-yield Socrata source** —
  3,868 raw records fetched, 572 net-new inserts after dedup. This dataset (38,679 records total)
  is the single best STR-registry source in the stack.
- **Texas Notary (571K records) yielded 0 net-new** — all 3,898 emails were already in the DB
  from prior harvests. The dedup guard is working correctly: re-running a drained dataset
  returns 0, which is expected, not a failure.
- **Discovery caveat confirmed:** `?$select=count(1)` on `data.texas.gov/resource/gmd3-bnrd`
  requires the SoQL count syntax — a plain `count(*)` does NOT work on Socrata. Use `?$select=count(1)`.
- **Total unique valid emails found:** 7,710. **Total new leads inserted:** 572.
- All inserts used `source='general-scout:licensing-board'` with the standard `WHERE NOT EXISTS`
  dedup guard on `email` (no unique constraint exists on the column).

## Connection note (Aug 26)

System-wide `PGUSER=memory_writer` env var causes `psql` peer-auth failures. Override with
`-U successbrian` for psql and `PGUSER=successbrian` for Python scripts that rely on
environment-driven DB auth. The scrape scripts hardcode `user='successbrian'` and are unaffected.
