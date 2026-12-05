# Sep 18 2026 — AI Scout Fast Pipeline (v3)

## Context
Second pipeline run on Sep 18 after initial v1 script crashed (Python `any()` generator bug). Optimized for speed by skipping GitHub profile checks.

## Method (v3 — Fast Pipeline)
1. HN Algolia REST API (6 queries, cached) → 63 unique authors
2. Top 30 by HN points (descending)
3. Direct GitHub commit search — NO profile check first (saves ~8 min vs v1)
4. 7s sleep between commit searches + 2s between authors
5. Fallback: pure `q=author:{handle}` if compound query returns empty

## Results
- 39 total leads extracted
- 9 selected for DB insertion (quality-filtered)
- 7 new people inserted (IDs 290720093–290720099)
- 2 already in DB (Stan Girard, Vincent Ping)
- 9/9 with confirmed emails

## Key Findings
- **HN authors with 48-318 HN points DO yield quality GitHub commit emails** — viable range extends beyond previously documented 300+ threshold
- **v3 skip-profile approach is ~2x faster** (5 min vs 12 min) with comparable yield
- **Corporate emails from HN cross-ref are valid**: @makenotion.com (Notion), @amazon.com (Amazon)
- **Skipped**: "yoko li" (handle-name mismatch), "Jingsi Zhu" (suspicious .si domain)

## Python Pitfall (Sep 18)
`any(handle in l.get("note", ""))` crashes with `TypeError: 'bool' object is not iterable` — string evaluated as truthy. Fix: `any(handle in l.get("note", "") for l in leads)` — always use generator expression.