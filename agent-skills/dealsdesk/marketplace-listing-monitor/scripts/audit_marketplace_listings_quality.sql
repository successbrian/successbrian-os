-- Marketplace Listings Data-Quality Audit (ecosystem_central, marketplace_listings)
-- One-shot sweep to surface the failure modes documented in marketplace-listing-monitor
-- pitfalls #8, #9, #14, #15. Run and eyeball each check's count — every check should be
-- ~0 except 'active_by_source' (informational).
--
-- Run:
--   PGPASSWORD='Succe55Brian!2026' psql -h 100.118.53.47 -U successbrian -d ecosystem_central \
--     -f audit_marketplace_listings_quality.sql
--
-- NOTE: hold no connection open during long non-DB work; this is read-only and fast.

\pset footer off

-- 1. Ghost listings: REJECTED/DROPPED tier but status still 'active' (pitfall #15). Expect ~0.
SELECT 'ghost_rejected_dropped_active' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND deal_tier IN ('REJECTED','DROPPED');

-- 2. Letter-grade tier leak (A/B/C/D/S from source condition grades) (pitfall #9). Expect ~0.
SELECT 'letter_grade_tiers' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND deal_tier IN ('A','B','C','D','S');

-- 2b. Real deep deals BURIED under letter grades — re-grade these, do NOT delete (pitfall #15).
SELECT 'letter_grade_deep_deals' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND deal_tier IN ('A','B','C','D','S') AND discount_pct >= 50;

-- 3. Negative-discount listings (market_value < price) — jawa.gg MV poison (pitfall #14).
SELECT 'negative_discount' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND discount_pct < 0;

-- 3b. -999.99/-1000 sentinel clamp (market_value poisoned to ~0) (pitfall #14).
SELECT 'sentinel_neg1000' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND discount_pct <= -999;

-- 4. Unflagged below-threshold leaks — 10% rule violation unless deal_flags protects (pitfall #8).
SELECT 'below_10pct_unflagged' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND discount_pct < 10
  AND (deal_flags IS NULL OR deal_flags::text = '{}'::text);

-- 5. Null-tier actives (ungraded but live).
SELECT 'null_tier_active' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND deal_tier IS NULL;

-- 6. Source-name case split — 'ebay' vs 'eBay' treated as two sources (data hygiene).
SELECT 'source_case_split' AS check, string_agg(DISTINCT source, ', ') AS sources
FROM marketplace_listings
WHERE lower(source) = 'ebay';

-- 7. Garbage rows leaking in (empty title / $0 price) — e.g. n8n empties.
SELECT 'garbage_empty_rows' AS check, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active' AND (title IS NULL OR title = '') AND price = 0;

-- 8. Active-pool source distribution (informational — jawa.gg dominance / churn).
SELECT 'active_by_source' AS check, source, COUNT(*) AS n
FROM marketplace_listings
WHERE status='active'
GROUP BY source
ORDER BY n DESC;
