# HN Algolia Business Keyword Queries — Sep 16, 2026

> When HN comment-phrase search is saturated, use HN Algolia REST API Show HN story search with business keyword queries instead.

## Background

HN Algolia comment-phrase search is fully saturated (0 new emails vs 9,500+ records). HN Algolia REST API story search is NOT saturated — same keywords return fresh Show HN story authors.

## Query Set (Sep 16, 2026)

10 business keyword queries yielded 188 unique founders (vs ~71 from generic "show hn founder"):
- "show hn" credit, small business, entrepreneur, financing, loan, invoice, payments, commerce, revenue, bootstrap
- Pattern: `"<show hn>" <business_concept>` — swap for current verticals

## Pipeline After HN Username Discovery

Each HN username → GitHub `search/commits?q=author:USERNAME` (7s sleep, 10 req/min limit).

## Sep 16 Results
| Batch | Checked | Emails | Rate |
|-------|---------|--------|------|
| 1 | 23 | 7 | 30% |
| 2 | 45 | 6 | 13% |
| Combined | 68 | 14 | 21% |

## Key Pitfalls
- ~50% HN usernames return HTTP 422 (hyphens, uppercase). Skip — do NOT retry.
- ~81% already in DB. When >80% dup rate, rotate to fresh keyword queries.
- 9 of 14 valid emails were net-new inserts in this session.
