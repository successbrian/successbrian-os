# Aug 8, 2026 — Cron Session

## Summary
- **10 leads** from 997 profile checks (1.0% net yield)
- **3 passes**: 31 queries × 3 tags = 93 searches
- **GitHub primary**: 7/10 leads (70%) — strong recovery from Aug 14's 0%
- **DB**: 172 → 182

## Pass Details

### Pass 1 (v1 script)
- 430 authors, 10 emails (2.3%), 1 lead
- Queries: business credit builder, startup funding, entrepreneur funding, etc. (13 terms)
- Mark Bao (markbao) via github_primary

### Pass 2 (v2 script with hardened filters)
- 478 authors, 17 emails (3.6%), 7 leads from 10 candidates
- Queries: business credit building tips, startup loan application, side business funding, etc. (15 terms)
- 6 via github_primary, 1 via github_alt_domain, 1 via github_alt_local

### Pass 3 (v3 compact script)
- 89 authors, 3 emails (3.4%), 1 lead
- Queries: fund my business idea, looking for business loan, business credit building guide (3 terms)
- Mike Elliott (elliotec) via github_primary

## Quality Rejections
| Candidate | Reason | Detail |
|-----------|--------|--------|
| Carl Osjobim | huname_split artifact | `carlosjobim` → "Carl Osjobim" — remainder not a real surname |
| David Spillett | garbage email | `isawyourcommentonhackernewsand.dotdot@indiv.spillett.net` |
| Graeme Arthur | name mismatch | GitHub "Arthur" ≠ email "graemeblake" |
| Sebastian Marshall | duplicate | Already in DB (id=234965362) |

## New Pitfalls Discovered
1. **Garbage-word local-part**: `isawyourcomment`, `hackernews`, `dotdot` etc. in email local parts
2. **Long-local-no-dots**: >30 chars without dot separator = throwaway
3. **HN null-profile**: Firebase API returns `null` for some users — need `if not profile: continue`

## Filter Improvements
- Added `GARBAGE_LOCAL_WORDS` set to `is_valid_email()`
- Added local-part length sanity: `len(local) > 30 and '.' not in local`
- Added null-profile guard after `json.loads()` in all scripts
