# people_unified Database Schema

**Created June 12, 2026** — Clean replacement for the old 14-database, 80+ table ecosystem.
**Design decisions:** Brian Lathe & Oliabo Edina Agent

## Core Design Principles

1. **One source of truth** — No duplicate tables, no Redis queues for data transfer
2. **Identity before contact** — A person exists whether they have 0 emails or 225
3. **Per-tool status** — Each enrichment tool gets its own status column (msv, holehe, maigret, searxng)
4. **Per-opportunity pipelines** — One person can be in multiple business pipelines with independent statuses
5. **JSONB for the weird stuff** — `extra_data` catches anything that doesn't have its own column

## 14 Tables

```
people_unified.people

├── people                  (identity + tool status + health + scoring)
├── emails                  (holehe-verified, 1 row per address)
├── phones                  (mobile, home, work)
├── addresses               (street, city, state, zip)
├── urls                    (websites, blogs, articles)
├── social_profiles         (instagram, twitter, youtube, linkedin, tiktok)
├── bios                    (biography, AI summaries)
├── mlm_affiliations        (company, dates joined/left, rank)
│
├── pipelines               (status per opportunity — oliabo, level, sipology, got_backup, etc.)
├── social_connections      (followers, following — from Instagram/Twitter)
├── personal_connections    (relatives, survivors, acquaintances — from obituaries/MSV)
│
├── conversations           (every interaction — email, call, text, in-person, zoom)
├── tasks                   (work items for agents — enrich, invite, follow up, research)
└── email_tracking          (send, open, bounce, reply, click per email address)
```

## people Columns (29 + extras)

```
IDENTITY          first_name | last_name | birthdate | deceased
LOCATION          city | state | country
SOURCE            source | sources[] (provenance chain) | created_date
STATUS            suspect | prospect | customer | downline | upline | crossline | vendor | other
HEALTH            smoker | diabetic | weightloss | pain
PROFESSION        occupation | interests[] (TEXT[])
CONTACT           primary_email | whatsapp
MLM               mlm_companies[] (TEXT[], quick filter)
SCORING           lead_score (00-99, SMALLINT) | tags[] (TEXT[])
ENRICHMENT        msv_date | msv_result | maigret_date | maigret_result
                  searxng_date | searxng_result
                  (result: NULL | found | not_found | error)
FLEXIBLE          extra_data JSONB | person_uuid UUID | old_lead_id INT
ENGAGEMENT        last_contact
```

### extra_data Convention

All agents MUST use consistent keys so data is queryable:

```json
{
  "youtube": "UC_xyz123",
  "reddit": "u/username",
  "linkedin": "https://linkedin.com/in/...",
  "age_range": "35-45",
  "income_estimate": "75k-100k",
  "health_goals": ["weight loss", "energy"],
  "product_interest": "EVOO",
  "searxng_findings": ["mentioned in local paper 2024", "volunteers at shelter"],
  "notes": "Their email bounced but they replied on LinkedIn",
  "business_name": "Edina Health & Wellness LLC"
}
```

## emails

```
id | person_id (FK) | email (TEXT, UNIQUE per person)
email_type (TEXT)    — primary, alt, work
holehe_status (TEXT) — valid | invalid | NULL (untried)
source (TEXT)        — msv, manual, scraped
created_at (TIMESTAMP)
```

## pipelines (per-opportunity tracking)

```
id | person_id (FK) | pipeline (TEXT) | status (TEXT)
city | state | country
email_id (FK → emails.id) | phone_id (FK → phones.id) | preferred_contact
date_entered | date_exited | exited_reason | entry_method
lead_score (SMALLINT) | notes | created_at | updated_at

status options: suspect | prospect | customer | downline | upline | crossline |
                closed_won | closed_lost | dormant | never_approached
```

One person, many pipeline rows. Never smush.

Examples:
```
person_id=42 | pipeline='oliabo_edina'  | status='prospect' | city='Edina'
person_id=42 | pipeline='oliabo_zoom'   | status='prospect' | city='Edina'
person_id=42 | pipeline='level'         | status='closed_lost' | exited_reason='not_interested'
person_id=42 | pipeline='sipology'      | status='closed_lost' | date_exited='2025-06-01'
```

## social_connections vs personal_connections

| Table | Source | What | Example |
|-------|--------|------|---------|
| social_connections | Instagram, Twitter, maigret | Digital connections | followers, following, mutuals |
| personal_connections | Obituaries, MSV, Church directories | Real-world connections | spouse, survivors, relatives, friends |

Each has its own FK back to people.

## Key SQL Patterns

### Exclude people already in Oliabo
```sql
WHERE NOT EXISTS (
  SELECT 1 FROM people.pipelines
  WHERE person_id = people.id
    AND pipeline = 'oliabo'
    AND status IN ('customer', 'downline', 'upline')
)
```

### Exclude people who said no
```sql
WHERE NOT EXISTS (
  SELECT 1 FROM people.pipelines
  WHERE person_id = people.id
    AND status IN ('closed_lost', 'dormant')
)
```

### Target by interest
```sql
WHERE interests && ARRAY['weight loss', 'nutrition', 'wellness']
```

### Target by health flag
```sql
WHERE weightloss = true OR pain = true
```

### Find people with emails for a specific pipeline
```sql
SELECT p.*, e.email
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
JOIN people.emails e ON e.person_id = p.id
WHERE pl.pipeline = 'oliabo_edina'
  AND pl.status IN ('suspect', 'prospect')
  AND p.lead_score > 40
  AND e.holehe_status IS NULL  -- not yet verified
```

## Migration Status (June 12, 2026)

Phase 1 complete: **1,357,993 people** migrated from ecosystem_central to people_unified.
Phase 2 partial: **551,608 emails** migrated.
Remaining to migrate: phones, addresses, social_profiles, connections, dossiers.
