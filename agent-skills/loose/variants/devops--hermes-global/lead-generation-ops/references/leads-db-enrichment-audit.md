# Leads DB Enrichment Audit — Schema, Coverage & Tool Fit

## When to Run This Audit

Whenever someone asks: *"Can our new tools enrich our existing leads?"* or *"What's in the leads database?"*

## Connection

```bash
# leads_db is on K11-Alpha, port 5432 (standard PG)
# Auth: pg_hba.conf scram-sha-256 (Tailscale IP)
PGPASSWORD="gamma_access_2026" psql -h 100.118.53.47 -p 5432 -U gamma_fleet -d leads_db -c "<query>"
```

## Audit Steps (in order)

### 1. Inventory Tables

```sql
\dt public.*
```

Key lead tables (as of June 2026):

| Table | Record Count | Content Type |
|-------|-------------|--------------|
| `leads` | ~88K | Mixed: 71K IL business venues + 12K HI individual MLM contacts |
| `leads_raw` | ~164K | Raw scraped Reddit/Facebook/Instagram data with JSONB payloads |
| `leads_enriched` | ~342K | Already-enriched individual humans with scored fields |
| `lead_scraps` | ~144 | Intel-style scraps |
| `lead_contacts` | 0 | Unused contact table |
| `sipology_leads` | 0 | Unused imported leads |
| `enrichment_queue` | N/A | Pending enrichment jobs |

### 2. Inspect Main Leads Table Schema

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'leads'
ORDER BY ordinal_position;
```

**Relevant enrichment columns:** email, phone, state, social_profiles (jsonb), source, company, first_name, last_name

### 3. Check Field Coverage (% Populated)

```sql
SELECT
  COUNT(*) as total,
  COUNT(email) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
  COUNT(social_profiles) FILTER (WHERE social_profiles IS NOT NULL AND social_profiles != '{}'::jsonb) as with_social_profiles,
  COUNT(phone) as with_phone
FROM leads;
```

### 4. Classify Leads as Individual vs Business

If first_name is a business name (e.g. "Equinox Lincoln Park") and last_name is "Prospect", these are **business venue records**, not individuals. Check:

```sql
-- Sample to detect business vs individual pattern
SELECT id, first_name, last_name, company, source
FROM leads LIMIT 15;
```

### 5. Check Enriched Data Quality

For the leads_enriched table, which has richer fields:

```sql
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'leads_enriched'
ORDER BY ordinal_position;
```

**Key enrichment fields:** email, social_profiles (jsonb array of URLs), social_graph (jsonb), location_city, location_country, follower_count_estimate, interests_tags, pain_points, talent_tags, influence_score

### 6. Assess Social Profile Coverage

The social_profiles column is JSONB with mixed types — array (URL strings) or object:

```sql
SELECT jsonb_typeof(social_profiles) as type, COUNT(*)
FROM leads_enriched
WHERE social_profiles IS NOT NULL AND social_profiles != '{}'::jsonb
GROUP BY 1;
```

**Typical values:** Reddit, Instagram, Twitter/X, LinkedIn, YouTube profile URLs

### 7. Check Location Distribution

For city-based campaign targeting:

```sql
SELECT location_city, COUNT(*) as cnt
FROM leads_enriched
WHERE location_city IS NOT NULL AND location_city != ''
GROUP BY location_city ORDER BY cnt DESC LIMIT 15;
```

### 8. Inspect Raw Leads for Usernames

The `leads_raw` table has a JSONB `data` column with handles, emails, bios:

```sql
-- Count extractable handles
SELECT COUNT(*) FILTER (WHERE data->>'handle' IS NOT NULL AND data->>'handle' != '') as with_handle,
       COUNT(*) FILTER (WHERE data->>'email' IS NOT NULL AND data->>'email' != '') as with_email
FROM leads_raw;
```

## Tool Fit Assessment

Based on what data exists, determine which Foxtrot4 tools apply:

| Data Type | Tool | Est. Time/Record | Total Est. |
|-----------|------|------------------|------------|
| Email | **Holehe** (checks 121 platforms) | ~5-10s | ~N hours (see note) |
| Username/Handle | **Maigret** (preferred, 509 sites + bio) | ~15-25s | ~N hours |
| Username/Handle | **Sherlock** (faster, 400 sites) | ~10-20s | ~N hours |
| Full name + company | ❌ No tool — needs Google/Instagram search | N/A | Manual approach |
| Business name | ❌ Needs Instagram follower scraping | N/A | Different pipeline |

**Parallelization:** Foxtrot4 has 4 cores — batch scripts can process 4 records simultaneously, reducing wall clock by ~4x.

**Email username extraction:** After Holehe identifies platforms, extract usernames from the results and feed them to Maigret for deeper profiling.

## City Coverage Check

For multi-city campaigns, check specific cities:

```sql
SELECT location_city, COUNT(*)
FROM leads_enriched
WHERE LOWER(location_city) IN ('chicago', 'edina', 'minneapolis', 'atlanta', 'nashville')
   OR LOWER(location_city) LIKE '%chicago%'
GROUP BY location_city ORDER BY cnt DESC;
```

**Typical pattern:** One city dominates (e.g. IL with 71K in `leads` table) while target cities have small counts. Business records in `leads` may be useful for Instagram follow-scraping (scrape followers of those gym/yoga/wellness venue accounts).

## Report Template

```
## Audit Summary

**Database:** leads_db on K11-Alpha (5432)
**Audit date:** YYYY-MM-DD

| Table | Records | With Emails | With Handles | With Social Profiles |
|-------|---------|-------------|--------------|---------------------|
| leads | N | N | N | N |
| leads_raw | N | N | N | — |
| leads_enriched | N | N | — | N |

**Lead classification:** X% individual humans, Y% business venues
**Target city coverage:** Chicago=N, Edina=N, Atlanta=N, Nashville=N
**Primary enrichment path:** [emails→Holehe] / [handles→Maigret] / [biz names→Instagram scrape]
**Total enrichment estimate:** ~N hours sequential, ~N/4 hours parallel on Foxtrot4
```
