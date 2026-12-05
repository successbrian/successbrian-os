# Session 2026-09-01 — Round 10 (Fresh Engineering / Curated Blog-List Repos)

## Run result
- **38 net-new clean** inserted (IDs 285033202–285033239), 0 bad, 0 dup.
- Source `blog-scout`, tags `['blogger']`, status `new`, `created_date=now()`.
- primary_email backfilled via **separate** psql UPDATE (38 rows) — the in-script
  backfill reports success but `conn.close()` rolls it back (no commit after the
  UPDATE). CONFIRMED AGAIN for the 3rd session running.

## Method
GitHub search API discovery (`awesome+blogs in:name`, `engineering+blogs in:name`,
`personal+blogs in:name`) → direct clone of 8 fresh curated blog-list repos at
depth 2000 → `clone-extract.py` → `filter-dedupe.py` → `insert-netnew.py`.

## Repos harvested (contributors = self-submitted bloggers)
| Repo | Authors | Yield |
|------|---------|-------|
| sumodirjo/engineering-blogs | 90 | TOP YIELD (1678 stars) |
| muchdogesec/awesome_threat_intel_blogs | 14 | solid |
| awesome-tips/blogs | 10 | solid |
| MartinsOnuoha/company-engineering-blogs | 9 | solid |
| theArjun/awesome-django-blogs | 9 | solid |
| jungilhan/awesome-blogs-android | 7 | small |
| androiddevnotes/awesome-google-engineering-blogs | 4 | tiny |
| erwanor/engineering-blogs | 2 | tiny |

145 raw authors → 62 after name/email filter → 39 net-new → 38 inserted
(1 dropped: "Android Dev Notes" — brand/org handle, awesomedevnotes@gmail.com,
added to `insert-netnew.py` drop_names).

## Drops this session (added to insert-netnew.py drop_names)
- "Android Dev Notes" (brand/org, repo maintainer handle).

## Next run (rotation)
- All 8 repos above now harvested at depth 2000 — do NOT re-sweep soon.
- Fresh high-star candidates NOT yet harvested (from search results, verify with
  `git clone --depth=1` before full clone):
  - `tilltue/awesome-blogs-ios` (82★), `wangrenjun/awesome-go-blogs` (35★),
    `mahseema/awesome-blogs` (56★), `yanxiyue/awesome-blogs` (53★),
    `shubh-agrawal/awesome-blogs` (52★), `inputsh/awesome-blogs` (44★),
    `pgilad/awesome-blogs` (38★), `ohmydevops/awesome-persian-blogs` (91★),
    `tpiliposian/awesome-web3sec-blogs-and-podcasts` (88★),
    `primaprashant/ml-engineering-blogs` (61★).
  - Note: many low-star `awesome-blogs` repos are single-maintainer (tiny yield).
    The `engineering-blogs`-family lists carry the real contributor volume.
  - Avoid the cirosantilli/china-dictatorship spam cluster and `gege-circle`
    (SEO spam) that pollute `personal+blogs in:name` results.

## Durable script fixes
- `insert-netnew.py` drop_names now includes "Android Dev Notes".
- No change to the in-script backfill (still broken) — keep running the separate
  `UPDATE ... FROM people.emails` after insert.
