-- Source diversity query: find all email-bearing sources for a city
-- Run every cycle alongside aggregate counts.
-- Pass city name parameter via sed or psql -v

SELECT 
    source, 
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
    ROUND(100.0 * COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') / COUNT(*), 1) as email_pct
FROM lead_scraper.oliabo_leads
WHERE city ILIKE :'city' || '%'
GROUP BY source
HAVING COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') > 0
ORDER BY with_email DESC;

-- Interpretation:
--   - npi_<city>_micro with 100% email = NPI enrichment active at scale
--   - Single-email sources = social/prospecting, broad but shallow
--   - Church directories = medium-volume, high-quality
--   - New sources appearing = upstream pipeline state change
