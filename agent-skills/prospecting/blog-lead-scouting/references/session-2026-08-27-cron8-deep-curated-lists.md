# Session Aug 27, 2026 (cron #8) — Deep curated-list re-mine, 345 net-new

## Result
345 net-new prospects inserted (IDs 271214540–271215884), source='blog-scout',
tags=['blogger'], status='new'. Personal emails only.

DB blog-scout total: 6,347 → 6,692 (+345). 

## What worked
Re-mining the curated-list / tutorial repos at HIGHER depth surfaced the long tail
that the depth-100 run missed. Cron #7 only got 2 authors from
`30-seconds/30-seconds-of-code` because depth-100 is too shallow. The pivot for cron #8
was depth-2000 on the high-yield curated-list repos:

| Repo | Depth | Authors | Net-new |
|------|-------|---------|---------|
| sindresorhus/awesome | 2000 | 695 | ~297 |
| github/training-kit | 2000 | 191 | ~40 |
| jnv/lists | 300 | 49 | ~13 |
| 30-seconds/30-seconds-of-code | 500 | 2 | 0 (shallow merges) |
| awesome-selfhosted/awesome-selfhosted | 500 | 2 | 0 (commits squash author diversity) |
| firstcontributions/first-contributions | 2000 | 24,847 | skipped (mostly low-quality, would 5x the DB lookup cost) |

**938 raw authors → 528 after filter → 348 net-new (one filter pass) → 345 after curated drop → 345 inserted (3 drop_names: GitHub Student, GitHub Teacher, itisshortemailaddress@gmail.com)**

## Notable high-signal prospects
- **Evan You** (yyx990803@gmail.com) — Vue.js creator, also contributes to sindresorhus/awesome
- **Adrien Torris** (adrientorris@gmail.com) — France-based developer
- **Jorge Bucaran** (jbucaran@me.com) — Japan-based, open-source maintainer
- **Adnan M.Sagar, PhD** (msagar@gmail.com)
- **Anas Fitiani** (anas.fitiani@gmail.com)
- **M. Fatih MAR** (mfatihmar@gmail.com)

Distribution by email domain: gmail.com 197/345 (57%), github.com 9, hotmail.com 6,
protonmail.com 5, gmx.de 4, outlook.com 4, mailbox.org 2, icloud.com 2, plus 116
unique personal-domain emails (developer-blog self-hosted, etc.) — strong ICP match.

## What was unreachable (re-confirming)
- Reddit r/blogging (HTTP 451) — still dead from this AS, can't pivot
- Twitter/X — no API key
- Pushshift — needs API key
- SearXNG Bing — content farms only
- Hacker News — empty

## Pitfall — GitHub Student/Teacher placeholder authors
Two of the training-kit commit authors are `GitHub Student` and `GitHub Teacher` —
placeholder account names that the upstream training kit uses. These pass the
`is_bad_name` regex (multi-word, not all caps) but the emails
`trainingdemos+githubstudent@github.com` and `training+teacher@github.com` are
placeholder addresses. They were dropped at the curated insert stage via `drop_names`.

## Pitfall — `itisshortemailaddress@gmail.com`
One real-looking name (`Artur Kornakov`) had a clearly-joke email local-part
`itisshortemailaddress`. Caught by the suspicious_email regex in the insert stage.

## Frontline
These 3 curated-list repos are now at depth-2000, which means further
re-mining them at higher depth will only yield low-yield long tail.
The remaining fresh frontier for blog-scout is:
- `sindresorhus/awesome` (already at 2000) — can try depth 5000 if the long tail
  still has a dupe rate below 50%
- Try fetching sindresorhus' OTHER list repos (he has 100+ list repos):
  `sindresorhus/awesome`, `awesome-electron`, `awesome-nodejs`, etc.
  Each will have a different author pool
- `jnv/lists` deeper re-mine (depth 1000)
- `sindresorhus/awesome-nuxt` `sindresorhus/awesome-react` `sindresorhus/awesome-react-components`
  `sindresorhus/awesome-electron` `sindresorhus/awesome-tap` (curated list cluster)

## Recommendation for cron #9
Try 5 of sindresorhus' other `awesome-*` list repos at depth 500. Each repo has
10-30 unique curated authors, but the union across 5 repos could yield 50-100
fresh net-new.
