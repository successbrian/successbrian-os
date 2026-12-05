# people_unified Schema Pitfalls (Fresno/Oliabo)

**Context:** Hard-learned from Aug 2026 Fresno prospecting cycles. The `people_unified` schema differs significantly from the legacy `ecosystem_central.lead_scraper.oliabo_leads` table.

## Critical Column Differences

| Legacy `oliabo_leads` | `people_unified.people` | Notes |
|----------------------|------------------------|-------|
| `full_name` | ❌ **Does NOT exist** | Use `first_name` + `last_name` |
| `notes` | ❌ **Does NOT exist** | Use `extra_data` jsonb |
| `phone` | ❌ **Does NOT exist** | Use `whatsapp` OR `people.phones` table |
| `email` | `primary_email` | Different name |
| `quality_score` | `lead_score` | Different name |
| `status` (free text) | `status` (CHECK constraint) | Only specific values allowed |
| `source` | `source` + `sources[]` | Array also available |
| `metadata` jsonb | `extra_data` jsonb | Different name |

## people.people Full Column List

```sql
id, first_name, last_name, source, sources[], city, state, country,
whatsapp, primary_email, lead_score,
msv_date, msv_result, maigret_date, maigret_result,
searxng_date, searxng_result, tags[], deceased, birthdate,
extra_data (jsonb), created_date, last_contact,
mlm_companies[], status, occupation,
smoker, diabetic, weightloss, pain, interests[],
last_processed_by, enriched_at, relationship_to_deceased,
vera_date, vera_result
```

## Phone Numbers: Separate Table

```sql
-- DO NOT insert phone into people.people.phone (column doesn't exist)
-- DO NOT insert phone into people.people.whatsapp unless it's WhatsApp

-- Correct: insert into people.phones
INSERT INTO people.phones (person_id, phone, phone_type, source)
VALUES (123, '5591234567', 'location', 'npi');
```

## Pipeline Linking: people.pipelines

```sql
-- Columns
person_id, pipeline, status, date_entered, date_exited,
entry_method, exited_reason, lead_score, notes,
created_at, updated_at, city, state, country,
email_id, phone_id, preferred_contact, temperature,
ready_close, forecast_revenue, forecast_close_date,
distributor_track, post_zoom_nurture, last_engagement_at,
campaign_type
```

**Critical constraints:**
- **NO `source` column** — use `entry_method`
- **NO `confidence_score` or `extra_data`** — use `lead_score` and `notes` (text, store JSON as string)
- **`status` CHECK constraint** — ONLY: `'suspect'`, `'prospect'`, `'customer'`, `'downline'`, `'upline'`, `'crossline'`, `'closed_won'`, `'closed_lost'`, `'dormant'`, `'never_approached'`
- **`'new'` is INVALID** — will fail silently or error

## Common INSERT Failures

| Failure | Cause | Fix |
|---------|-------|-----|
| `column "notes" does not exist` | Using `notes` in people.people | Use `extra_data` jsonb |
| `column "phone" does not exist` | Using `phone` in people.people | Use `whatsapp` or `people.phones` |
| `column "full_name" does not exist` | Using `full_name` | Use `first_name`, `last_name` |
| `CHECK constraint failed` on status | Using `'new'` | Use `'suspect'` |
| `column "source" does not exist` on pipelines | Using `source` in pipelines | Use `entry_method` |

## Correct INSERT Pattern

```sql
INSERT INTO people.people
    (first_name, last_name, source, sources, city, state, country,
     whatsapp, primary_email, lead_score,
     tags, deceased, extra_data, created_date, status, occupation)
VALUES
    ('John', 'Smith', 'nashville_search', ARRAY['nashville_search'],
     'Fresno', 'CA', 'US',
     '5591234567', 'john@example.com', 55,
     ARRAY['wellness','health'],
     false,
     jsonb_build_object('discovery_method','nashville_search','discovery_date','2026-08-29'),
     NOW(), 'suspect', 'chiropractor')
ON CONFLICT DO NOTHING;

-- Link to pipeline
INSERT INTO people.pipelines
    (person_id, pipeline, status, lead_score, city, state, country, entry_method, date_entered)
VALUES
    (123, 'oliabo_nashville', 'suspect', 55, 'fresno', 'CA', 'US', 'npi_spotcheck', NOW()::date)
ON CONFLICT DO NOTHING;

-- Insert phone
INSERT INTO people.phones (person_id, phone, phone_type, source)
VALUES (123, '5591234567', 'location', 'npi')
ON CONFLICT DO NOTHING;
```

## Indexes for Fast Dedup

```sql
-- Key indexes used by NOT EXISTS dedup pattern
idx_people_name_lower        ON lower(first_name), lower(last_name)
idx_people_city_lower        ON lower(city)
idx_people_name_state        ON first_name, last_name, state
idx_people_name_lower_concat ON (lower(first_name) || ' ' || lower(last_name))
```

## Verified Aug 29, 2026

- 462 NPI leads inserted using correct schema
- 7,658 duplicate pipeline links cleaned
- 18 garbage leads marked `status='bad'`
- All inserts used `'suspect'` status, `extra_data` jsonb, `whatsapp` for phone