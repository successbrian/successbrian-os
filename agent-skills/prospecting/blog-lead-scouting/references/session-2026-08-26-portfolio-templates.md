# Session 2026-08-26 — Portfolio/Personal-Site Templates (NEW category)

## Result: 31 net-new inserted, 24 email dupes (44% dupe rate). DB IDs 269250755–269250785.

## Repos scanned (8, all --depth=100)

| Repo | Qualified | Net-new | Notes |
|------|-----------|---------|-------|
| ashutosh1919/masterPortfolio | 18 | 14 | **Standout** — React portfolio, rich personal-email pool, ~0% name dupe |
| saadpasta/developerFolio | 11 | 9 | **Standout** — React portfolio, all personal gmails |
| bchiang7/v4 | 4 | 4 | Brittany Chiang's portfolio (people clone it) |
| soumyajit4419/Portfolio | 4 | 3 | React portfolio |
| onwidget/astrowind | 13 | 0 | **EMAIL-SATURATED** — all 13 already in DB (prior sessions) |
| shadcn/taxonomy | 5 | 0 | **EMAIL-SATURATED** |
| leerob/leerob.io | 9 | 0 | **EMAIL-SATURATED** |
| mldangelo/personal-site | 1 | 0 | Only institutional @gaia-x.eu email — dropped |

**Verdict:** Portfolio/personal-site templates are a FRESH high-yield category (comparable to
blog-starters; timlrx/tailwind-nextjs-starter-blog was the earlier 65-author goldmine).
Astro/Next.js starter repos (astrowind, taxonomy) and leerob.io are now email-saturated — skip
unless doing a depth=300 refresh months later.

## Filters applied this session (reuse)

- **Company/institutional email drop:** @meilleursagents.com (Nathan Abondance), @gaia-x.eu
  (Yassir Sellami), @...WELLPOINT.COM (Ashutosh Hathidara's corporate email — kept his gmail).
- **Name↔email mismatch drop** (git config uses another person's email): Shingo Inoue
  <leko.noor@gmail.com>, Soumyajit Behera <ashish454570@gmail.com>, Tamal Das
  <gyansujan69@gmail.com> — unrelated local-part is a red flag when it's a DIFFERENT first name.
- **Surname-first reorder** (email confirms): "Canciu Costin" <costin.canciu@gmail.com> → Costin Canciu.
- **ALL-CAPS normalize:** SAKSHAM JOSHI → Saksham Joshi; Mathieu KHALEM → Mathieu Khalem.
- **Initials drop:** "VJS Pranavasri" (initials first name).

## Insert path (working, psycopg2 2.9.12)

1. `psycopg2.connect(dbname="people_unified", user="successbrian", host="/var/run/postgresql")`
2. `SELECT setval('people.people_id_seq', (SELECT MAX(id) FROM people.people), true)` (drift guard)
3. Email dedup: `SELECT email FROM people.emails WHERE email = ANY(%s)` (list of emails).
4. Name dedup: `SELECT first_name, last_name FROM people.people WHERE source='blog-scout'`
   (only 4-5K rows — load whole set, no VALUES %s needed).
5. `INSERT ... VALUES (nextval('people.people_id_seq'), %s, %s, 'blog-scout', ARRAY['blogger'], 'new') RETURNING id`
6. `INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout')`
7. Single transaction, commit at end.

**Gotcha hit this session:** `VALUES %s` with a tuple-of-tuples param in psycopg2 raises
"not all arguments converted" (it treats the outer tuple as N params, not 1). Load the whole
small set instead of building a VALUES list.

## Next targets (portfolio/blog-starter, still fresh)

- More portfolio templates: adrianhajdin/project_*, gautamkrishnar/*, other bchiang7 repos,
  developerFolio-adjacent, mldangelo/portfolio variants.
- Next.js blog starters: timlrx siblings, other tailwind-nextjs-starter forks.
- Astro themes beyond astrowind (it's saturated): chrismwilliams/astro-theme-cactus variants.
