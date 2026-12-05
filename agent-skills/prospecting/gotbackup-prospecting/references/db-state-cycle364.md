# Cycle #364 DB State (2026-08-12 ~8:00am)

## Pool: lead_scraper.public.oliabo_leads

| Metric | Count |
|--------|-------|
| Total pool | 4,911 |
| Named (with first_name) | ~535 (10 deployed this cycle) |
| Unnamed | ~4,366 |
| With email | ~3,367 (10 deployed this cycle) |

## Cumulative Deployment

- **Total leads:** 1,822 (#1804 → #3449)
- **Eight straight full-capacity cycles:** #357→#358→#359→#360→#361→#362→#363→#364
- **Remaining:** ~525 named + ~4,366 unnamed (~52 cycles at 10/cycle)

## Korean Cluster Progress (Cycle #364)

| Surname | Total | Deployed | Status |
|---------|-------|----------|--------|
| Kim | 18 | 2 | — |
| Chang | 16 | 4 | +1 (Choong #3442) |
| Choi | ~3 | 2 | +1 (Crystal #3441); ~1 remaining |
| Jung | ~6 | 2 | +1 (Kathryn #3443); ~4 remaining |
| Cho | ~2 | 1 | +1 (Yeon #3440) — NEW surname |
| Park | ~2 | 0 | 🔴 DEPLETED — 0 email-bearing |
| Lee | ~3 | 0 | 🔴 DEPLETED — 0 Korean |
| Others | ~5 | 0 | Cycle #365 target |

**Korean Cluster: 11/41 deployed (26.8%)**

## VACUUM ANALYZE — COMPLETED

- people_unified.people vacuumed at 2026-08-12 04:08, analyzed at 04:08
- n_dead_tup: 335,853 cleared; 204,420,955 live rows
- **people_unified prospecting UNBLOCKED** — nurse, teacher, real-estate, mental health queries viable again

## Fourth Presbyterian Chicago Discovery

10 church staff with @fourthchurch.org emails found in oliabo_leads during Cycle #364 exploratory query. See `references/fourth-presbyterian-chicago.md`.

## Provider Mix Evolution

Cycle #364: 4 Gmail + 3 Yahoo + 2 AOL + 1 MSN — balanced across generations and communities.

## Next Cycle (#365) Strategy

1. 🇰🇷 Kang, Han, Song, Oh, Yoon tier (new Korean surnames)
2. 🏛️ First Fourth Presbyterian deployment
3. 🩺 Nurse/teacher from people_unified (freshly vacuumed)
4. 📧 Hotmail legacy connectors (underexploited)
5. 🔍 Arbonne/Herbalife/Melaleuca company-name pattern search in notes
