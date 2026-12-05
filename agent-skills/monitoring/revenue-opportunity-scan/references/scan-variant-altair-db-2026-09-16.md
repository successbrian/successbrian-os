# Altair DB Scan Variant — Sep 16 2026

**Context:** User's SOUL.md scan routine references tables that exist in the `altair` DB, NOT `ecosystem_central`. When scanning per SOUL.md instructions, use this variant table map.

## Altair DB Scan Map (verified Sep 16 2026)

| Scan target | Altair DB location | Status | Notes |
|---|---|---|---|
| marketplace_listings | `altair.public.opportunity_mine` | EXISTS | Cols: id, source_agent, opportunity_type, title, description, potential_value, confidence, status, metadata(jsonb), created_at. No buy_score — value is `potential_value`. |
| deal_pipeline | NONE in altair DB | MISSING | No deal_pipeline/dealsdesk schema in altair. |
| crypto_intel_log | NONE in altair DB | MISSING | Closest: `ecosystem.intel_targets` (stale 35+ days as of Sep 16). |
| mlm_companies | `altair.mlm_companies` | EXISTS | 653+ rows. STALE (last_scraped Aug 13). Cols: id, name, status, founders(text[]), website, founded_date, collapsed_date, source_urls(jsonb), scam_type, behindmlm_url, businessforhome_url, last_scraped_at, created_at, updated_at. |
| content_ideas | `altair.content_ideas` | EXISTS | Cols: id, title, source_url, content_type, status, priority, target_keyword, search_volume(text), competition, trend_direction, monetization_angle, launch_date, creator_name, price_point, niche, notes, created_at, updated_at. |
| KB push target | `altair.public.knowledge_bridge` | EXISTS | Cols: id, target, source, message, created_at. Push via `psql -d altair -c "INSERT INTO public.knowledge_bridge (target, source, message) VALUES (...)"` |

## Key Difference from Ecosystem_central Scan

The canonical skill map targets `ecosystem_central.public` for 4 of 5 tables. The SOUL.md variant targets `altair` DB and uses `opportunity_mine` instead of `marketplace_listings`. Both may be valid — `ecosystem_central` is the production data DB, `altair` is Brian's personal DB with different tables.

**When in doubt, query BOTH DBs:** Check `to_regclass` in both `ecosystem_central` and `altair` before declaring a table missing.

## Verified Queries (Sep 16 2026 session)

```sql
-- Opportunity mine high-value
SELECT id, source_agent, opportunity_type, title, potential_value, confidence, status, created_at
FROM public.opportunity_mine ORDER BY potential_value DESC;

-- New today
SELECT * FROM public.opportunity_mine WHERE created_at >= CURRENT_DATE;

-- MLM staleness
SELECT created_at, updated_at FROM altair.mlm_companies ORDER BY created_at DESC LIMIT 5;

-- Content ideas ready for production
SELECT * FROM altair.content_ideas WHERE status IN ('ready', 'ready_for_review');

-- Altair KB push (verified working — note: column order target, source, NOT source, target)
INSERT INTO public.knowledge_bridge (target, source, message)
VALUES ('all', 'altair', 'brief message here');
```
