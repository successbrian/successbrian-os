# BC Scout Sep 16 Session — Empirical Metrics

> Session data for calibrating future cycle expectations.

## Pipeline Metrics (Sep 16, 2026)

| Stage | Count | Yield |
|-------|-------|-------|
| HN Algolia Show HN authors found | 71 | — |
| HN Firebase about-field checked | 71 | 5 emails (7%) |
| HN about-field emails new | 3 | — |
| GitHub commit cross-ref on HN founders | 35 | 2 new names+emails |
| **Total new prospects** | **6** | **8.5% of authors checked** |
| Already in DB (duplicate) | ~33 of checked | ~47% duplicate rate |
| Enriched by pipeline post-insert | 4/6 | 67% within minutes |

## Key Observations

1. **HN about-field yield this session (7%) exceeded the documented 2.6%** — varies by cycle. Plan for 2-5% safe estimate, 7%+ possible.
2. **GitHub commit yield on HN founders is volatile** — 5.7% this session vs documented 56% (Sep 17) and 0.1% (Sep 17 alt). Never rely on GitHub as primary.
3. **HN Show HN author pool saturates fast** — 47% already in DB after 71 checks. When hitting >80% duplicates, switch to fresh HN Algolia queries with different keywords (business, B2B, ecommerce, marketing).
4. **HN about-field empty name** — several profiles returned `name: ""` but had valid emails in `about`. Parse name from email local part when HN name is empty.
5. **Combined Sep 16 total: 14+ new BC scout records** (8 from earlier sources per SOUL.md + 6 from this session).

## Source Status (Sep 16)

| Source | Status | Yield |
|--------|--------|-------|
| Reddit | ❌ 403 IP-blocked | Dead |
| Twitter v2 | ❌ 401 no bearer | Dead |
| HN Algolia comment-phrase | ❌ Saturated | 0 new |
| **HN about-field** | ✅ Primary | 2.6-7% |
| GitHub commit email | ⚠️ Fluctuating | 0.1-56% |
| HN Algolia REST API | ✅ Working | Author discovery |
