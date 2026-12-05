# Enricher Pipeline — Status Lifecycle (June 10, 2026)

Meghan's people-scout system runs on Foxtrot4 (upgraded to 16GB for Gemma 4 12B).
Eventually Gamma and more machines. They pull names directly from PostgreSQL.

## The Flow

```
lead_finding (this skill)
  → stores as status='pending' in lead_scraper.oliabo_leads
  → Meghan's enricher queries WHERE status='pending'
  → sets status='processing' while working
  → writes back enriched data (email, phone, social)
  → sets status='new' when ready for outreach
```

## Status Meanings

| Status | Who Sets | Meaning |
|--------|----------|---------|
| `pending` | This agent | Name found, needs enrichment — no email yet |
| `processing` | Meghan's system | Currently being enriched |
| `enriched` | Meghan's system | Enrichment complete, data returned |
| `new` | This agent | Has email/phone, ready for email outreach |
| `june11_invited` | Email batch | Invited to event — never re-send |

## The enricher_status Field

On `lead_scraper.people` table only (not on oliabo_leads):
```
enricher_status TEXT DEFAULT 'pending'
  'pending' → Not yet processed
  'processing' → Currently being enriched
  'enriched' → Complete
  'failed' → Could not enrich
```

## Fields Meghan's System Enriches

- email (primary)
- phone
- social_profiles (jsonb)
- profession
- age / birthdate
- spouse
- location
