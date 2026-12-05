# Obituary Name Finding — 24/7 Prospecting Technique (June 10, 2026)

## Why Obituaries
Obituaries list surviving family members (spouses, children, siblings) — all living people with community ties. Commenters on obituary pages also provide names. Funeral homes serve specific geographic areas, making this ideal for targeted local prospecting.

## Process

### 1. Find Funeral Homes in Target Area
Morris Nilsen Funeral Chapel (serves Richfield/Bloomington/Edina/South Minneapolis):
```
https://www.morrisnilsen.com/obituary/
```

### 2. Extract Survivor Names
Scrape obituary pages, look for "survived by", "survivors", "surviving family", "preceded in death by" sections. Extract person names (First Last pattern) excluding common words.

### 3. Also Extract Commenter Names
Many obituary pages allow comments. Commenters are friends, colleagues, neighbors who knew the deceased — local people.

### 4. Store as `pending` for Enrichment

```sql
INSERT INTO lead_scraper.oliabo_leads (city, full_name, source, notes, quality_score, status)
VALUES ('edina', 'Jane Doe', 'obituary_survivor', 'Survivor of John Doe - Morris Nilsen Funeral Chapel', 30, 'pending');
```

## 24/7 Automation (Multi-Cron Architecture)

The obituary mining runs daily at 9am via the `oliabo-obit-miner` cron, with supporting `oliabo-social-vetter` (30min) and `oliabo-deep-dive` (30min) crons completing the pipeline.

**Important:** Star Tribune (startribune.com) is blocked by Vercel/Cloudflare — every request returns HTTP 429. The obit miner only accesses Pioneer Press and Legacy.com. As of June 10, 2026, we have ZERO Star Tribune obituaries in the database. A bypass solution has been requested from Meghan.

See the main skill's "24/7 Prospecting Automation" section for the full cron table.

## Lead Lifecycle for Names (Updated June 10)

- `pending` → waiting for Meghan's enrichment pipeline (direct PostgreSQL query, no dump file)
- `processing` → currently being enriched by Meghan's system
- `enriched` → email/phone returned, ready to become `'new'` for outreach

## Pipeline.leads Source
The `pipeline.leads` table in `ecosystem_central` has names from directories. Edina alone had 684 real person names. Available for all cities:
```sql
INSERT INTO lead_scraper.oliabo_leads (city, full_name, phone, source, notes, quality_score, status)
SELECT COALESCE(NULLIF(LOWER(p.city),''),'minneapolis'), p.name, p.phone, 'pipeline_leads', 'Auto pipeline lead', 30, 'pending_export'
FROM pipeline.leads p WHERE p.name ~ '^[A-Z][a-z]+ [A-Z][a-z]+$'
AND NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads m WHERE m.full_name = p.name AND LOWER(m.city) = COALESCE(NULLIF(LOWER(p.city),''),'minneapolis'))
LIMIT 500;
```

## Avoiding Combinatorial Garbage
`leads_db` has 36M+ MN records from `source='edina_hermes_scout'` that are algorithmically generated (random names + MLM company names, no real phones). Filter with:
```sql
WHERE source != 'edina_hermes_scout' AND phone != '' AND first_name ~ '^[A-Z]' AND last_name ~ '^[A-Z]'
```

Only 58 real leads with phones exist in the entire MN leads_db.
