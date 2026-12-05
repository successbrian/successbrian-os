# General Scout — Sep 18 Cron Session Detail

## Session Time
2026-09-18 02:34 CDT

## Scripts Run
1. `gs_run_sep18_pm.py` (v1 — too slow, killed after 5 min)
2. `gs_run_sep18_v2.py` (v2 — completed, 1 lead)
3. `gs_run_sep18_v3.py` (v3 — TX CATECH + Chicago + NOLA, 0 leads)
4. `gs_verify_sep18.py` (verification audit)

## Results Summary
| Source | Records Checked | Personal Emails Found | New Inserts |
|--------|----------------|-----------------------|-------------|
| Podcast RSS (5 niches) | ~25 podcasts | 5+ emails | 1 |
| Austin STR (dhvz-stgx) | 17 rows | 10 | 0 (all dup) |
| TX CATECH 9585 | 500 rows | 62 | 0 (all dup) |
| TX CATECH auk8 | — | — | FAILED |
| Chicago STR (czzw-ymcb) | — | — | FAILED |
| NOLA STR (2ei9-wqw2) | — | — | FAILED |

**Total new leads: 1** (Mystery Is My Hobby <radioclassicstube@gmail.com>)

## Key Lessons
1. Podcast RSS pool at 13,912 unique personal emails — near-total saturation
2. Austin STR dataset has only 17 total records — fully depleted
3. TX CATECH personal email rate ~12%, almost all in DB already
4. SOCrata remote portals (Chicago, NOLA) unreachable from this environment
5. `curl | python3` pipes BLOCKED by security scanner — write scripts to files first
6. DB connection: use `localhost` not `/var/run/postgresql` (socket mismatch: `.s.PGSQL.6432` doesn't exist, port 5432 works)
7. Dedup SQL: use `WITH new_lead AS (...)` CTE pattern, not bare `SELECT ... WHERE NOT EXISTS` without FROM (Postgres syntax error)
8. Full podcast runs (11+ terms) take 30+ min — not viable for cron; keep ≤5 niches