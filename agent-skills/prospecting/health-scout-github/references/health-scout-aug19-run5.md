# Health Scout — Aug 19 Run #5 (Date-window narrowing + portfolio depth exhaustion)

## Summary: 9 net-new people / 10 emails

- **Date:** Aug 19, 2026 (cron, 3 passes)
- **Method:** date-qualified `pushed:>DATE` search + `git clone --depth 15` + `git log --format=%an|%ae` (zero core API), plus portfolio page-2/3 depths.
- **Prior state:** 1003 people / 982 emails (health-scout source).
- **Result:** ~90 unique repos cloned, 44 raw leads, 9 net-new people / 10 emails after email-dedup. Cumulative **1012 / 992**.

## Key finding: date window vs. saturation

- `pushed:>2026-08-16` (3-day window) → only 2 net-new (Diego Pereira, Lynsey Fairbairn). The rest of the fresh repos' committers were repeat contributors already in DB.
- Broadening to `pushed:>2026-08-07` (12-day) → surfaced ~68 repos but ~80% dupe rate. Reappearing names (already in DB): Justin Willhite, Yannis Karagiannidis, Roberto Pereira, Iacob Pastina, Chad Larson, Jack Wallner, Saad Serfraz, Geovanny Cordero, Björn Lindh, Md Imran Hasan, Keita Okano.
- At ~100% saturation the date-qualified angle is thinning fast — expect 1-3 net-new per ~30 repos cloned.

## Portfolio page-2/3 depths — NOW EXHAUSTED

These were the "remaining untested" portfolio angles flagged in SKILL.md. Mined this run:
- `epidemiology+data+portfolio` p2+p3 → 1 new (Kehinde Odewabi)
- `clinical+data+science+portfolio` p2+p3 → 1 new (Zhan Zhao)
- `health+data+science+portfolio` p2 → 2 new (Kostas Kalaitzidis, Wendy Wong)
- `medical+informatics+portfolio` p2 → 1 new (Kousha Sarpari, 2 emails)
- `biostatistics+portfolio` p2 + `public+health+analytics+portfolio` p2 → mostly dupes (Matthew Kostelny, Mohammad Maliki Rafli, Sujon Mia, Eugene Hernandez, Anbarasu Arumugham)
- New rephrases (0 yield): `inflammation+data+analysis+portfolio`, `nutrition+metabolic+health+portfolio`
- `diabetes+data+science+portfolio` p1 → 0 net-new (all dupes)

## Net-new leads (DB IDs 238373162–238373170)

1. Diego Pereira — diego.dick97@gmail.com — glucose tracker
2. Lynsey Fairbairn — lynsey.fairbairn18@gmail.com — weight tracker
3. Archit Nangavaram — architnangavaram123@gmail.com — Ozempic opinion modeling
4. Anthony Sena — asena5@its.jnj.com — Semaglutide app (OHDSI/J&J)
5. Kousha Sarpari — koushasarpari@gmail.com + kousha.sarpari@med.uni-goettingen.de — medical research
6. Kostas Kalaitzidis — kon.kalaitzidis@gmail.com — health data science
7. Zhan Zhao — zz1461153@gmail.com — health data science
8. Kehinde Odewabi — kehindeodewabi@gmail.com — public health informatics
9. Wendy Wong — wendy-wong@live.com — health data science

## Conclusion

Niche is ~100% saturated. Both remaining veins — the big-org contributor sweep (Run #3/#4) and the portfolio page-depths (this run) — are now exhausted. Strong candidate for cron retirement/rotation to a less-mined niche.
