# Session 2026-09-01 — Round 8 (Deep Re-sweep + Fresh Curated Lists)

## Run result
- **256 inserted → 248 net-new clean** (8 marked `status='bad'` for role/generic
  email local-parts `info@`/`email@`/`github@`/etc). IDs 284833502–284834757.
- Source `blog-scout`, tags `['blogger']`, status `new`, `created_date` backfilled.

## Method
3-stage pipeline (`clone-extract.py` → `filter-dedupe.py` → `insert-netnew.py`).
No GitHub search API (rate-limited); direct clone of pre-verified repos.

### Deep re-sweeps (were shallow in Round 7 — big author jump at depth 500)
| Repo | Round 7 depth | Round 8 depth | authors |
|------|---------------|---------------|---------|
| kilimchoi/engineering-blogs | 150 | 500 | 87 → 387 |
| rShetty/awesome-podcasts | 100 | 500 | 130 → 228 |
| jkup/awesome-personal-blogs | 50 | 500 | 85 → 96 |

### Fresh curated lists (found via GitHub search API `in:name`, 1-2 reqs)
- `crispgm/awesome-engineering-blogs` (16 authors)
- `chase-seibert/engineering-manager-blogs` (12 authors)
- `marek5050/awesome-ai-engineering-blogs`, `mental2008/awesome-blogs`,
  `leoxiewl/awesome-blog` (small, 1-2 authors each)

## Bugs fixed (durable, in scripts)
1. **`insert-netnew.py` omitted `created_date`** → all 256 rows got NULL
   `created_date` (col has NO DB default). FIXED: INSERT now sets
   `created_date = now()`. Backfilled the 256 rows post-hoc.
2. **`filter-dedupe.py` BAD_EMAIL missing hostname suffixes** → `.local`/`.home`/
   `.lan`/`.localdomain`/`attlocal`/`.cable.` emails slipped through
   (`arasuvel@D005.local`, `brad@Brads-MacBook-Pro.local`). FIXED: added to BAD_EMAIL.
3. **`filter-dedupe.py` is_bad_name missing** → `"a.k.a"/"aka"` junk
   (`Akhil a.k.a Enforcer007`) and initial-only words (`A. Oguzhan Ozdemir`,
   `BJ Burns`) slipped. FIXED: added both checks.

## Re-confirmed known bug
`insert-netnew.py`'s in-script `UPDATE ... FROM people.emails` primary_email
backfill reports success but leaves `primary_email=NULL` (248 rows hit it again).
**Run the backfill as a SEPARATE psql command after insert.** Do not rely on the
in-script backfill.

## Dedup / quality
- 448 raw candidates after filter → 264 net-new → 256 inserted.
- 0 duplicate emails (248 distinct). 0 bad names/emails after cleanup.
- 163 of 256 had free-provider personal emails (gmail/outlook/protonmail/etc.);
  remainder are personal domains (nederlof.com, billmann.de, colin-gourlay.com)
  or company domains (canva/hubspot/heroku — valid ICP per Round 7 doctrine).

## Next run (rotation)
- All three re-swept lists now fully harvested at depth 500. Do NOT re-sweep again
  soon — diminishing returns.
- Fresh curated-list candidates to try (pre-verify with `git ls-remote`): search
  `https://api.github.com/search/repositories?q=engineering+blogs+in:name` and
  `q=awesome+personal+blogs` for NEW repos not yet harvested. 86/195 total results
  exist; harvest the curated-list ones (self-submitted blogger contributors).
- GitHub search API works for 1-2 discovery requests before rate-limit; use it
  sparingly to find fresh repos, then direct-clone.
