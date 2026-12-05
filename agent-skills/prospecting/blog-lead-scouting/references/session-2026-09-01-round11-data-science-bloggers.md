# Session 2026-09-01 — Round 11 (Data-Science Bloggers + Engineering-Blog List Re-Sweep)

## Run result
- **34 net-new clean** inserted (IDs 285198694–285198727), 3 drops, 0 bad, 0 dup emails.
- Source `blog-scout`, tags `['blogger']`, status `new`, `created_date=now()`.
- primary_email backfilled via **separate** psql UPDATE (34 rows) — in-script backfill
  still broken (reports success then rolls back on `conn.close()` with no 2nd commit).
  CONFIRMED AGAIN for the 4th session running.

## Method
GitHub search API discovery (`awesome+blogs in:name`, `engineering+blogs in:name`,
`personal+blogs in:name`, `blog+list in:name`) → direct clone of 9 repos at depth 2000
→ `clone-extract.py` → `filter-dedupe.py` → `insert-netnew.py`.

## Repos harvested (contributors = self-submitted bloggers)
| Repo | Authors | Yield |
|------|---------|-------|
| kilimchoi/engineering-blogs (depth-2000 re-sweep; was depth 500 in R8) | 394 | high volume but ~95% name/email dup |
| rushter/data-science-blogs (6338★) | 96 | **TOP NET-NEW — data science bloggers, fresh ICP** |
| crispgm/awesome-engineering-blogs (305★) | 16 | small |
| tpiliposian/awesome-web3sec-blogs-and-podcasts | 2 | tiny |
| tilltue/awesome-blogs-ios | 2 | tiny |
| primaprashant/ml-engineering-blogs | 1 | tiny |
| mahseema/awesome-blogs | 1 | tiny |
| shubh-agrawal/awesome-blogs | 1 | tiny |
| yanxiyue/awesome-blogs | 2 | tiny |

515 raw authors → 306 after name/email filter → 37 net-new → 34 inserted
(3 dropped via `insert-netnew.py` drop_names: "Self Learn Data Science" (brand),
"Sublime Balloon" (handle), "Ben Pryke" (dup of "Benjamin Pryke", same email
ninjakannon@hotmail.com)).

## Key finding
`rushter/data-science-blogs` (6,338★) is a NEW high-signal source. Its 96 contributors
are self-submitted data-science bloggers — a fresh ICP pool (content creators who
monetize/write) distinct from the saturated engineering-blog lists. All 34 net-new this
session came from rushter + one (Rémi Delhaye) from the kilimchoi re-sweep.

## Drops this session (added to insert-netnew.py drop_names)
- "Self Learn Data Science" (brand/handle, selflearn.datascience@gmail.com)
- "Sublime Balloon" (handle, sublime.balloon@gmail.com)
- "Ben Pryke" (dup of "Benjamin Pryke", same email)

## Next run (rotation)
- All 9 repos above now harvested at depth 2000 — do NOT re-sweep soon.
- Fresh candidates from this session's discovery queries (verify with
  `git clone --depth=1` before full clone):
  - `chase-seibert/engineering-manager-blogs` (27★) — pre-verified OK this run, not cloned
  - `nshntarora/blogs.engineering` (24★), `jitendra3109/EngineeringBlogs` (18★),
    `derFunk/german-engineering-blogs` (15★), `krondorl/engineering-blogs` (12★),
    `BharatKalluri/indian-engineering-blogs` (6★), `wangrenjun/awesome-go-blogs` (35★)
    (all pre-verified OK this run, not cloned).
  - `ohmydevops/awesome-persian-blogs` (91★) pre-verified OK — Persian names, lower
    English-outreach ICP fit; hold.
  - Bigger new idea: `qianguyihao/blog-list` (2802★, Chinese) and
    `donnemartin/awesome-aws` (14K★) are adjacent list repos with large contributor
    pools; assess ICP fit before committing a run.
  - Avoid the cirosantilli/china-dictatorship spam cluster and `gege-circle` (SEO spam).
