# Business Credit Scout — Aug 7, 2026 Session

## Leads Found: 7

| ID | Name | Email | HN User | Context |
|----|------|-------|---------|---------|
| 234909157 | Vinh Quốc Nguyễn | vinh@mailwip.com | kureikain | Bank account/credit card for single member LLC |
| 234909158 | Aaron Kulbe | hackernews@kulbe.name | akulbe | Dun and Bradstreet number |
| 234909159 | Josh Klontz | josh.klontz@gmail.com | jklontz | Small business bank account |
| 234909160 | Charlie Park | charlie@charliepark.org | charliepark | Getting customers billing info |
| 234909161 | Zeke Gabrielse | ezekg@yahoo.com | ezekg | Venture capital route with side project |
| 234909162 | Stefan Magnuson | styrmis@gmail.com | styrmis | Offer to work for free in SF |
| 234909163 | Victor Perl | hn@victorperl.com | cucho | Where to incorporate SaaS startup |

## Queries Used (28 total across 5 rounds)

**Round 1 (search endpoint, 9 queries):** business credit card, small business loan, startup funding, need business funding, raise capital small business, how to get business loan, seeking investor startup, business credit vs funding, llc business credit — 74 unique authors, 2 emails → 1 candidate (Vinh)

**Round 2 (search endpoint, 8 queries):** business credit score, business credit building, ein business credit, corporate credit card, sole proprietor credit card, dun and bradstreet business, nav business credit — 40 new authors, 1 candidate (Aaron), 4 known dupes

**Rounds 3-4 (search_by_date + broader):** All 0-result queries — search_by_date endpoint returns empty for multi-word business credit queries

**Round 5 (search endpoint, 10 queries - broader intent):** business idea validate, started business advice, sole proprietor llc, business bank account, freelancer business credit, side project business llc, business expenses credit card, business funding options, small business started, incorporate business advice — 93 unique authors, 7 candidates (5 new after dedup)

## Key Learnings

- **search_by_date is broken for business queries** — returns 0 results for multi-word queries. Only `search` endpoint works.
- **Broader intent queries work better** — "business bank account", "sole proprietor llc", "incorporate business advice" found new authors not surfaced by direct "business credit" queries.
- **Yield improved:** 7 from ~170 profile checks = 4.1% (lower than Aug 6's 8% but more total leads).
- **Comment tag** in queries returned no additional useful results beyond stories/ask_hn.
- **mailwip.com** (Vinh): email forwarding service — legitimate but unusual. Left in DB, Brian can evaluate.

## Total Cycle Stats

- 28 queries, ~167 unique authors checked
- ~50 GitHub API calls for name verification
- 7 new leads inserted
- 1 dupe excluded (Dan Grover — already in DB)
- ~45 minutes total
