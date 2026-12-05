# Sep 7, 2026 — Method Effectiveness Ranking for Business Credit Scout

## Cron Session Results: 6 Prospects Inserted (Target: 5-10)

| Rank | Method | Script | Prospects | Notes |
|------|--------|--------|-----------|-------|
| 1 | GitHub Commit Search (business credit terms) | `business_credit_prospector.py` | **6** | Only fresh source; cache harvest exhausted |
| 2 | Show HN + GitHub Commit Extraction | `credit_scout_showhn.py` | 0 | Not run this session |
| 3 | HN Broad Phrase Search | `credit_scout_hn_broad.py` | 0 | Not run this session |
| 4 | HN API Comment Search (v3) | `credit_scout_v3.py` | 0 | Saturated — skip |
| 5 | Fresh Repo Mining | `credit_scout_github_fresh_bizcredit.py` | 0 | Not run this session |
| 6 | Cache Harvest | `credit_scout_followup_harvest.py` | 0 | 83 grade≥2 candidates, all already in DB |

## Key Learnings

1. **HN API search is fully saturated** — 0 yield. Skip entirely.
2. **GitHub commit search for business credit terms is the only fresh source** — 6/6 prospects from this method alone.
3. **Cache harvest is exhausted** — All 83 candidates from `/tmp/bizcredit_repos_fresh` already in DB from prior cycles.
4. **prospector.py email contamination bug** — The script reuses a single `email` variable across loop iterations; JSON output shows the same email for all entries. Filter from live stdout, not the JSON file.
5. **GitHub rate limit hit after first query** — 10 of 14 search terms returned 403. Only first 2 terms yielded candidates. Need authenticated token or slower cadence for full run.

## Recommended Next-Run Priority

1. Run `business_credit_prospector.py` with GitHub token for higher rate limit
2. Discover NEW unmined repos for fresh repo mining
3. Skip HN API comment search, cache harvest, fresh repo mining until new cache built
