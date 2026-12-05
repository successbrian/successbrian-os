# Database Schemas — Verified Aug 7, 2026 (Cycle #14)

**Connection:** Unix socket as `successbrian` (no password needed):
```bash
psql -h /var/run/postgresql -U successbrian -d lead_scraper
psql -h /var/run/postgresql -U successbrian -d people_unified
psql -h /var/run/postgresql -U successbrian -d leads_db
```

## `lead_scraper.public.oliabo_leads` (lead_scraper database)

**SCHEMA CONFIRMED via `\d` Aug 7, 2026.** This table HAS `taxonomy_description` — use it as the primary profession filter. The old claim that it didn't exist was wrong (confusion with a different database).

```sql
column_name          |          data_type
---------------------+-----------------------------
 id                  | integer
 npi_number          | character varying          -- NPI registry ID
 first_name          | character varying
 last_name           | character varying
 full_name           | character varying          -- PRIMARY display field
 address_line1       | character varying
 address_city        | character varying          -- from NPI data
 address_state       | character varying          -- two-letter (e.g., 'MN')
 address_zip         | character varying
 phone               | character varying
 email               | character varying
 taxonomy_description| character varying          -- ⭐ BEST profession filter (e.g., 'Chiropractor')
 taxonomy_code       | character varying
 city                | character varying          -- campaign tag (may differ from address_city)
 source              | character varying
 source_url          | text
 notes               | text                       -- RICH profession/context data
 location_city       | character varying          -- from source data
 location_state      | character varying
 status              | character varying
 quality_score       | integer
 metadata            | jsonb
 created_at          | timestamp without time zone
 updated_at          | timestamp without time zone
```

**⭐ `taxonomy_description` is the single best field for profession targeting.** Use `WHERE taxonomy_description ILIKE '%chiropractor%'` for precise results. Filter out garbage sources: `AND source NOT ILIKE '%searxng%'` (search-engine results, non-people). For NPI-only records without city/location context, be selective — they're high-volume but low-context for prospecting.

### Working Profession Queries (verified Aug 2026, taxonomy_description approach):

```sql
-- ⭐ PREFERRED: taxonomy_description filter (precise, fast)
-- Chiropractors
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE taxonomy_description ILIKE '%chiropractor%'
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 15;

-- Nurses / NPs
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE (taxonomy_description ILIKE '%nurse%' OR taxonomy_description ILIKE '%nursing%')
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 15;

-- Dentists
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE taxonomy_description ILIKE '%dentist%'
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 15;

-- Dietitians / Nutrition
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE (taxonomy_description ILIKE '%dietitian%' OR taxonomy_description ILIKE '%nutrition%')
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 10;

-- Mental health (counselors, therapists, psychologists)
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE (taxonomy_description ILIKE '%psychologist%' OR taxonomy_description ILIKE '%counselor%'
    OR taxonomy_description ILIKE '%therapist%' OR taxonomy_description ILIKE '%mental health%')
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 10;

-- Massage / Acupuncture
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE (taxonomy_description ILIKE '%massage%' OR taxonomy_description ILIKE '%acupunctur%')
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 10;

-- FALLBACK: notes-based search (for professions not in taxonomy_description)
-- Pastors / church (taxonomy_description has 'clergy'/'chaplain', not 'pastor')
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE (taxonomy_description ILIKE '%clergy%' OR taxonomy_description ILIKE '%pastor%'
    OR taxonomy_description ILIKE '%chaplain%')
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 10;

-- MLM crossover (notes-based — MLM companies listed in notes field)
SELECT id, full_name, taxonomy_description, address_city, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE (notes ILIKE '%doterra%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%young living%'
    OR notes ILIKE '%rodan%' OR notes ILIKE '%sipology%' OR notes ILIKE '%melaleuca%'
    OR notes ILIKE '%monat%' OR notes ILIKE '%usana%' OR notes ILIKE '%optavia%'
    OR notes ILIKE '%beachbody%' OR notes ILIKE '%mary kay%' OR notes ILIKE '%herbalife%'
    OR notes ILIKE '%scentsy%' OR notes ILIKE '%pampered chef%' OR notes ILIKE '%avon%'
    OR notes ILIKE '%color street%' OR notes ILIKE '%it works%')
  AND source NOT ILIKE '%searxng%'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 15;

-- NPI_REGISTRY_FRESH source (high volume, phones available, needs email enrichment)
SELECT id, full_name, taxonomy_description, address_state, phone, notes, source
FROM public.oliabo_leads
WHERE source = 'npi_registry_fresh'
  AND full_name IS NOT NULL AND full_name <> ''
ORDER BY id DESC LIMIT 20;
```

## `lead_scraper.oliabo_edina_leads` (ecosystem_central)

```sql
column_name     |          data_type
----------------+-----------------------------
 id             | integer
 full_name      | text
 email          | text
 phone          | text
 city           | text
 source         | text                       -- KEY FILTER
 notes          | text
 quality_score  | integer
 status         | text
 event_date     | date
 grade          | text
 created_at     | timestamp without time zone
 updated_at     | timestamp without time zone
```

**NOTE: NO `first_name`, `last_name`, `state`, or `lead_score` columns exist.** Use `full_name`, `city`, `quality_score`.

### Working Queries:

```sql
-- Displaced MLM
SELECT full_name, source, LEFT(notes,80)
FROM lead_scraper.oliabo_edina_leads
WHERE source = 'ex_sipology_fresh';

-- Small business / wellness
SELECT full_name, source, LEFT(notes,80)
FROM lead_scraper.oliabo_edina_leads
WHERE source IN ('yoga_edina_fresh', 'wellness_center', 'chamber_edina_fresh');

-- Deduplicated random sample (PostgreSQL DISTINCT+ORDER BY RANDOM workaround)
SELECT full_name, source, LEFT(notes,80)
FROM (
  SELECT DISTINCT ON (full_name) full_name, source, notes
  FROM lead_scraper.oliabo_edina_leads
  WHERE full_name IS NOT NULL AND full_name != ''
    AND full_name NOT ILIKE '%unknown%' AND full_name NOT ILIKE '%john doe%'
  ORDER BY full_name, quality_score DESC NULLS LAST
) sub
ORDER BY RANDOM()
LIMIT 20;
```

## `people_unified.people` (people_unified)

```sql
column_name              |          data_type
-------------------------+-----------------------------
 id                      | integer                   -- use NEXTVAL for inserts
 first_name              | text
 last_name               | text
 source                  | text
 sources                 | ARRAY
 city                    | text
 state                   | text
 country                 | text
 whatsapp                | text
 primary_email           | text
 lead_score              | smallint
 msv_date                | timestamp
 msv_result              | text
 maigret_date            | timestamp
 maigret_result          | text
 searxng_date            | timestamp
 searxng_result          | text
 tags                    | ARRAY                     -- categorical tags
 deceased                | boolean
 birthdate               | date
 extra_data              | jsonb
 created_date            | timestamp
 last_contact            | timestamp
 mlm_companies           | ARRAY
 status                  | text
 occupation              | text                      -- NOT 'profession'
 smoker                  | boolean
 diabetic                | boolean
 weightloss              | boolean
 pain                    | boolean
 interests               | ARRAY
 last_processed_by       | text
 enriched_at             | timestamp with time zone
 relationship_to_deceased| text
```

**CRITICAL: occupation is `occupation` NOT `profession`. `ORDER BY RANDOM()` TIMES OUT on this table** — use `ORDER BY id DESC LIMIT N` or narrow WHERE first.

### Working Queries:

```sql
-- Nurses
SELECT first_name, last_name, occupation, city, state, source
FROM people.people
WHERE occupation ILIKE '%nurse%'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND first_name != '' AND last_name != ''
LIMIT 15;

-- Realtors (recent records only — avoids RANDOM timeout)
SELECT first_name, last_name, occupation, city, state, source
FROM people.people
WHERE occupation ILIKE '%realtor%' OR occupation ILIKE '%real estate%'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
ORDER BY id DESC
LIMIT 20;
```

## `leads_db.people_pool` (leads_db database)

**Full schema discovered Aug 7, 2026 (Cycle #14) via `\d`.** Previously only 8 columns documented; actual schema has 27+ columns. The table is heavily Hawaii MLM-focused — most records tagged with "Oliabo meeting Edina June 11".

```sql
column_name           |            Type             | Notes
----------------------+-----------------------------+---------------------------
 id                   | integer                     | Auto-increment PK
 handle               | character varying(255)      | Reddit/username handle
 platform             | character varying(50)       | Default: 'reddit'
 source_url           | text                        |
 subreddit            | character varying(255)      | e.g., 'r/HawaiiMLM'
 post_title           | text                        |
 comment_text         | text                        |
 content_context      | text                        |
 discovered_at        | timestamp without tz        |
 last_seen_at         | timestamp without tz        |
 status               | character varying(50)       | Default: 'new'
 priority_score       | double precision            |
 enriched_at          | timestamp without tz        |
 real_name            | character varying(255)      | ⭐ PRIMARY name field
 email                | character varying(255)      | ⭐ Verified emails exist
 bio                  | text                        |
 social_links         | jsonb                       | Default: '{}'
 pain_points          | jsonb                       | ⭐ Rich pain-point data (e.g., recruitment challenges)
 interests_tags       | jsonb                       | ⭐ Tags: MLM, Network Marketing, Health Products, etc.
 talent_score         | integer                     |
 talent_tags          | jsonb                       |
 campaign_fit         | jsonb                       | Oliabo qualification
 overall_score        | double precision            |
 notes                | text                        | Contains phone numbers, WhatsApp status, location
 language             | character varying(50)       |
 languages            | text[]                      |
 crypto_interest_score| integer                     |
```

### Key columns for Got Backup prospecting:
- **`real_name`** — the actual person's name (NOT `name`, which doesn't exist)
- **`email`** — verified emails on many records (e.g., pamuyeda@gmail.com, tkawakami2013@gmail.com)
- **`pain_points`** — JSON array with specific pain points like "Recruitment challenges in MLM", "Difficulty retaining team members", "Competition from other MLM companies" — these are direct Got Backup conversion hooks
- **`interests_tags`** — JSON array with tags like "network marketing", "health products", "business growth", "MLM business growth"
- **`campaign_fit`** — JSON with Oliabo meeting qualification
- **`notes`** — often contains phone numbers (E164 format), WhatsApp status, and location (e.g., "Waimanalo, HI")

### Working Query:
```sql
SELECT id, handle, real_name, email,
       pain_points::text,
       interests_tags::text,
       notes
FROM people_pool
WHERE real_name IS NOT NULL AND real_name <> ''
  AND real_name NOT ILIKE '%unknown%'
  AND real_name NOT ILIKE '%john doe%'
ORDER BY id DESC
LIMIT 20;
```

### Hawaii MLM Pattern (Cycle #14):
The Hawaii cluster has 18+ Oliabo-qualified MLM distributors with verified emails. They're pre-vetted for network marketing opportunities. Pain points show classic displaced-MLM signals (recruitment struggles, team retention, MLM competition) — all solvable by Got Backup's universal-appeal product. Two were added to the lead list this cycle (#162 Taylor Kawakami, #163 Pamela Uyeda). More available for future cycles.

## `intel_hub_prod.mlm_leads` (intel_hub_prod database) — ⭐ Cycle #66 DISCOVERY

4,400+ enriched MLM/wellness leads with verified emails. GOLDMINE for Edina/Twin Cities core-market prospecting. Connect via `psql -h localhost -d intel_hub_prod`.

```sql
column_name        |          data_type
-------------------+-----------------------------
 id                | bigint                     -- ~4,482 records
 reddit_handle     | text
 thread_id         | bigint
 thread_title      | text
 thread_url        | text
 engagement_score  | integer                    -- default 0
 enrichment_status | text                       -- 'Pending_Manual','In_Review','Verified','Rejected','Enriched'
 found_socials     | jsonb                      -- default '[]'
 found_names       | text[]
 karma             | integer                    -- default 0
 interests         | text[]                     -- ⭐ KEY COLUMN: tags like "Wellness Interest", "Pastor", "Fitness Studio Owner"
 real_name         | text                       -- ⭐ PRIMARY name field
 contact_email     | text                       -- ⭐ Verified emails
 contact_phone     | text                       -- Rarely populated
 linkedin_url      | text
 twitter_handle    | text
 github_handle     | text
 personal_bio      | text                       -- Often has ", MN" location tag
 notes             | text                       -- Source provenance (e.g., "source: oliabo_leads_import")
 assigned_at       | timestamp with time zone
 verified_at       | timestamp with time zone
 created_at        | timestamp with time zone
 updated_at        | timestamp with time zone
```

**Key characteristics:**
- Record IDs 2549-2647: Edina/Twin Cities professionals (chiropractors, pastors, Chamber, wellness, fitness)
- Record IDs 4400+: Wellness-interest imports, many MN-based with AOL/msn/hotmail emails
- `enrichment_status = 'Enriched'` is the only useful filter — other statuses lack real names
- NO phone numbers in almost all records — cross-reference by NAME against leads-found.md
- The `interests` array tags professions: "Pastor", "Chiropractic Clinic", "Fitness Studio Owner", "Wellness Entrepreneur", "Wellness Interest", etc.
- Records with `real_name = 'Wellness Professional'` are generic — skip them
- The `personal_bio` field often ends with ", MN" — Edina-area confirmation

### Working Query:
```sql
SELECT id, real_name, contact_email, interests, notes, personal_bio
FROM intel_hub_prod.mlm_leads
WHERE enrichment_status = 'Enriched'
  AND real_name IS NOT NULL AND real_name != ''
  AND real_name NOT ILIKE '%wellness professional%'
  AND real_name NOT ILIKE '%meetup%'
  AND contact_email IS NOT NULL
ORDER BY id ASC;
```

Cross-reference EVERY candidate by name against `leads-found.md` before deploying — `grep "<last_name>" leads-found.md`. This table has been mined once (Cycle #66, 10 leads) and has ~50+ deployable names remaining.

## `intel_hub_prod.entity_intel` (intel_hub_prod) — UNEXPLORED

45K records, 93% `low_quality`. Mostly empty names. Waste of time for Got Backup.

## `lead_scraper.chamber_members` — BLOCKED

Permission denied. Don't retry.

## leads-found.md Section Order

1. Header (timestamp, total count, disclaimer)
2. How This List Works
3. REAL ESTATE (Agents, Brokers, Lenders)
4. HEALTHCARE (Nurses, Doctors, Chiropractors, Wellness)
5. EDUCATORS (Teachers, Superintendents, Coaches)
6. SMALL BUSINESS OWNERS & ENTREPRENEURS
7. DISPLACED MLM DISTRIBUTORS
8. PASTORS & CHURCH LEADERS
9. COMMUNITY LEADERS & INFLUENCERS
10. WELLNESS PROFESSIONALS (Bonus cross-reference)
11. Cycle Notes (per-cycle entries with findings)
