# Email Table Pipeline Depth — Critical Discovery (June 12, 2026)

## The Problem

I reported "28 Edina-area emails available" to Brian. He questioned me: "are you sure you're looking in our big database?" He was right to question — I was only checking `lead_emails` (571 records).

## The Full Picture

| Table | Total Records | MN Unsent | Source |
|-------|--------------|-----------|--------|
| `lead_emails` | 571 | ~26 | Old scout cycles |
| `emails` | **972,932** | **~767,403** | MSV enrichment pipeline |

## The Correct Query

```sql
-- PROPER UUID JOIN (NOT ::text cast — that kills index usage)
SELECT l.id, l.full_name, l.quality_score, l.location_city, e.id as eid, e.email
FROM lead_scraper.oliabo_leads l
JOIN lead_scraper.emails e ON e.person_id = l.person_uuid
WHERE l.status NOT IN ('june11_invited','june24_invited','deceased','bad')
  AND (e.bounce_count IS NULL OR e.bounce_count = 0)
  AND (l.location_city ILIKE ANY(ARRAY['edina%','minneapolis%','bloomington%', ...]))
  AND (l.quality_score IS NOT NULL AND l.quality_score > 0)
ORDER BY l.quality_score DESC
LIMIT 250;
```

## Indexes That Make This Fast

Both `emails.person_id` and `oliabo_leads.person_uuid` are UUID types with B-tree indexes:
- `idx_emails_person ON lead_scraper.emails (person_id)` ✅
- `idx_oliabo_leads_uuid ON lead_scraper.oliabo_leads (person_uuid)` ✅

## Why `lead_emails` Is Misleading

`lead_emails` is populated by old Hermes scout cron cycles. The new Frazer CMS, NPI provider, and church directory names get enriched by MSV into the `emails` table via the `people` table. Since MSV was restarted June 11, it hasn't re-processed the new names yet. When it does, those emails will appear in the `emails` table linked via `person_id = person_uuid`.

## How Multiple Emails Per Person Work

The `emails` table can have multiple records per person (same `person_id`). This happens when MSV finds multiple email addresses for the same person from different sources. For sending, pick the first non-bouncing one:

```sql
SELECT DISTINCT ON (l.id) l.id, l.full_name, e.email
FROM lead_scraper.oliabo_leads l
JOIN lead_scraper.emails e ON e.person_id = l.person_uuid
WHERE ...;
```

## Always Check Both Tables

Before every send campaign:
1. `SELECT COUNT(*) FROM lead_scraper.lead_emails WHERE ...` — old scout data
2. `SELECT DISTINCT ON (l.id) ... FROM lead_scraper.emails e JOIN ...` — MSV-enriched data
