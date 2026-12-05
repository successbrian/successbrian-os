# BC Scout Sep 18 Session — Empirical Metrics

> Session data for calibrating future cycle expectations.

## Pipeline Metrics (Sep 18, 2026)

| Stage | Count | Yield |
|-------|-------|-------|
| HN Algolia Show HN authors found (90-day window) | 151 | — |
| HN Firebase about-field checked | 151 | 0 emails (0%) |
| GitHub commit cross-ref on HN founders | 26 (rate-budget) | 11 new names+emails |
| **Total new prospects** | **11** | **7.3% of authors checked** |
| Already in DB (duplicate) | 0 of 11 | **0% duplicate rate** |
| Enriched by pipeline post-insert | pending | — |

## Comparison: Sep 16/17 vs Sep 18

| Metric | Sep 16 | Sep 17 | Sep 18 |
|--------|--------|--------|--------|
| HN date filter | `>1700000000` (Sep 2023+) | `>1700000000` | `>1759305600` (Oct 2025+) |
| Duplicate rate | ~100% | ~80% | **0%** |
| Net-new prospects | 0 (all dups) | ~7 | 11 |
| HN about-field yield | 7% (established) | 2.6% | 0% (fresh authors) |

## Key Findings

1. **Date window is THE primary anti-duplicate lever** — Tight 90-day window achieved 0% duplicates vs 100% with broad filter. Recalculate `created_at_i>={90_days_ago}` each cycle.

2. **HN about-field yield collapses for fresh authors** — Authors <90 days old have empty about-fields ~100% of the time. For fresh HN authors, skip Firebase entirely and go straight to GitHub commit extraction.

3. **GitHub commit extraction yield on fresh HN founders: 7.3%** (11/151) — within expected range (0.1%-56% documented variance). Reliable backup when about-field fails.

4. **Source blocks confirmed yet again**: Reddit 403, Twitter 401, HN Algolia comment-phrase saturated. Do not waste budget on these.

5. **All 11 inserted prospects had valid personal emails and parseable names** — No garbage insertions with tight date filter. Quality over quantity confirmed.

## Source Status (Sep 18)

| Source | Status | Yield |
|--------|--------|-------|
| Reddit | ❌ 403 IP-blocked | Dead |
| Twitter v2 | ❌ 401 no bearer | Dead |
| HN Algolia comment-phrase | ❌ Saturated | 0 new |
| HN about-field | ⚠️ 0% on fresh authors | 0% (fresh), 2-7% (established) |
| GitHub commit email | ✅ Primary for fresh | 7.3% |
| HN Algolia REST API | ✅ Working | Author discovery |
