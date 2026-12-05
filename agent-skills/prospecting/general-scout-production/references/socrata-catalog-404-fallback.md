# Socrata Catalog API 404 Fallback (Sep 17 2026)

## Problem
Socrata Catalog API (`https://data.socrata.com/api/catalog/v1?q=...&search_context=datasets`) returned 404 for all 7 general-scout search queries (notary, contractor, real estate, professional, vacation rental, tourist permit, contractor reg).

## Verified Working Alternatives
- **Direct dataset queries**: `https://<domain>/resource/<id>.json` works fine (verified: Austin dhvz-stgx, Seattle s7df-xba4, Orlando ssrj-rbua)
- **Catalog API with simpler query**: `https://data.socrata.com/api/catalog/v1?q=short+term+rental&limit=3` returned results when tested via Python (no `search_context` parameter)

## Recommendation
When the catalog API returns 404s for all queries:
1. Skip catalog-based discovery — it's degraded
2. Use known dataset list from `general_scout_str_fresh_sep16.py` `DATASETS` constant as fallback
3. For fresh datasets, try catalog API WITHOUT `search_context` parameter
4. Use `general_scout_str_fresh_sep16.py` — it has a curated list of datasets already
