# Session 2026-09-01 — Round 12 (Fresh Small Curated Blog-List Repos + Data-Science/Engineering)

## Run result
- **11 net-new clean** inserted (IDs 285578956–285578963, 285579007–285579009).
- Source `blog-scout`, tags `['blogger']`, status `new`, `created_date=now()`.
- primary_email backfilled via **separate** psql UPDATE (in-script backfill still rolls back
  on `conn.close()` with no 2nd commit — CONFIRMED AGAIN, 5th session running).

## Method
GitHub search API discovery (`blog list in:name`, `awesome blogging in:name`,
`data science blogs in:name`) + Round 11 "next run" candidates → pre-verify all with
`git clone --depth=1` → depth-2000 clone of 13 repos (2 batches) → `clone-extract.py`
→ `filter-dedupe.py` → `insert-netnew.py`.

## Repos harvested (Round 12a — 8 net-new)
| Repo | Authors | Notes |
|------|---------|-------|
| jitendra3109/EngineeringBlogs | 14 | top yield (5 net-new) |
| chase-seibert/engineering-manager-blogs | 12 | mostly name/email dup (prior sessions) |
| thedataincubator/data-science-blogs | 8 | 2 net-new |
| MLWhiz/data_science_blogs | 4 | 1 net-new (Rahul Agarwal was dup) |
| nshntarora/blogs.engineering | 3 | 1 net-new |
| wangrenjun/awesome-go-blogs | 3 | — |
| brandonhimpfen/awesome-blogging | 1 | owner only (dup) |
| brandonhimpfen/awesome-blogging-monetization | 1 | owner only (dup) |

## Repos harvested (Round 12b — 3 net-new)
| Repo | Authors | Notes |
|------|---------|-------|
| derFunk/german-engineering-blogs | 5 | 1 net-new (Oliver Kopp); 1 dropped (Andreas Katzig role email) |
| krondorl/engineering-blogs | 2 | 1 net-new (Adam Burucs) |
| BharatKalluri/indian-engineering-blogs | 4 | 1 net-new (Bharat Kalluri, repo owner) |
| caitlinhudon/company_data_science_blogs | 2 | company-blog contacts → filtered |
| hilmanski/awesome-blogging-platform | 1 | owner only (dup) |

## Filter additions (durable)
- COMPANY_EMAIL += `@ottonova.de`, `@yodle.com` (company-domain leakage, personal-name@company).
- drop_names += `Andreas Katzig` (`github@photono.de` = throwaway git-commit role email).

## Key finding
These are all SMALL repos (1–14 authors each), so yield is thin (~11 net-new total). The big
curated lists (rushter 6338★, kilimchoi, sindresorhus `awesome-*` family, markodenic,
vuejs/awesome-vue) are already harvested. The long-tail of small `*-blogs` / `awesome-blogging`
repos is now largely drained too.

## Next run (rotation)
- Remaining un-harvested / adjacent large pools (assess ICP fit before committing):
  - `qianguyihao/blog-list` (2802★, Chinese — hold, low English-outreach fit)
  - `donnemartin/awesome-aws` (14K★) — assess ICP fit
  - `ohmydevops/awesome-persian-blogs` (91★) — hold (Persian)
  - `brandonhimpfen/awesome-travel-blogging` (5★) — on-topic sub-niche
  - `hilmanski/awesome-blogging-platform` already harvested (owner only)
- Fresh discovery query ideas: `"awesome" personal blog in:name`, `"blogroll" in:name`,
  `"blog directory" in:name`, `"indie blogs" in:name`, `"rss" blog list in:name`.
- Consider pivoting back to HN Phase 1 (profile about-field emails) or podcast RSS
  term-rotation for fresh yield if GitHub curated-list pool stays thin.
