# Sep 6, 2026 — Method Effectiveness Ranking for Business Credit Scout

## Session Results: 8 Prospects Inserted (Target: 5-10)

| Rank | Method | Script | Prospects | Notes |
|------|--------|--------|-----------|-------|
| 1 | GitHub Commit Search (business credit terms) | `business_credit_prospector.py` | **6** | Searches GitHub commits for terms: "building business credit", "business credit score", "company credit", "corporate credit card", "duns number business", "EIN business credit", "vendor tradeline setup", "credit builder service", "funding round", "just raised funding" |
| 2 | Show HN + GitHub Commit Extraction | `credit_scout_showhn.py` | **2** | Finds Show HN founder posts, extracts real names + commit emails from GitHub. Rate-limited after ~20 authors (10 req/min unauthenticated) |
| 3 | HN Broad Phrase Search | `credit_scout_hn_broad.py` | 0 | 42 valid emails found but 0 name-extractable prospects |
| 4 | HN API Comment Search (v3) | `credit_scout_v3.py` | 0 | 662 authors checked, all skipped (saturated) |
| 5 | Fresh Repo Mining | `credit_scout_github_fresh_bizcredit.py` | 0 | 15 candidates, all already in DB |
| 6 | Cache Harvest | `credit_scout_followup_harvest.py` | 0 | 83 grade≥2 candidates, all already in DB |

## Key Learnings

1. **HN API search is fully saturated** — 0 yield from 662 unique authors. The skill note "HN yield plateaued at ~3 prospects/run" is now effectively 0.

2. **GitHub commit search for business credit terms is the new primary engine** — 6/8 prospects from this method alone. Terms targeting business credit/funding vocabulary in commit messages finds actual business owners.

3. **Show HN + GitHub commit extraction works but rate-limits fast** — Only 20-30 authors checkable per run before GitHub API 403. Need authenticated token or slower cadence.

4. **Fresh repo mining caches are exhausted** — All 14 repos from Aug 29 bank already mined; follow-up harvest of 14 cached clones yielded 0 new inserts.

5. **HN broad phrase search finds emails but not names** — 42 valid emails but extraction from email local-part or comment text failed for all. Names not self-disclosed in those comments.

## Recommended Next-Run Priority

1. Run `business_credit_prospector.py` with expanded business-credit search terms
2. Run `credit_scout_showhn.py` with GitHub token for higher rate limit
3. Discover NEW unmined repos (not in any prior bank) for fresh repo mining
4. Skip HN API comment search (v3) — saturated
5. Skip cache harvest — exhausted