# Unified People Database — `people_unified`

**Created:** June 12, 2026  
**Location:** `people_unified` database on `localhost:5432`  
**Schema:** `people` (all tables)  
**Owners:** `postgres` (granted to `successbrian`, `memory_writer`, `gamma_fleet`)

## Design Philosophy

One identity table + ten detail tables. Every agent writes what it finds, reads what it needs. No duplication, no ambiguity, no competing over the same pool.

A person exists the moment we have ANY fragment — a name, an Instagram handle, a YouTube URL, a Reddit username. Everything else is discovered later.

## Tables

### `people` — Identity + Tool Status

| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | Unique ID |
| first_name | TEXT | |
| last_name | TEXT | |
| source | TEXT | Origin (frazer_cms, npi, church, instagram) |
| sources | TEXT[] | Full provenance chain |
| city | TEXT | |
| state | TEXT | |
| country | TEXT | Default 'US' |
| whatsapp | TEXT | |
| primary_email | TEXT | Shortcut to best-known email |
| lead_score | SMALLINT (00-99) | Quality signal |
| msv_date | TIMESTAMP | When MSV last ran |
| msv_result | TEXT | NULL | found | not_found | error |
| maigret_date | TIMESTAMP | |
| maigret_result | TEXT | NULL | found | not_found | error |
| searxng_date | TIMESTAMP | |
| searxng_result | TEXT | NULL | found | not_found | error |
| tags | TEXT[] | Labels: {edina_50mi, health_interest, ex_sipology} |
| deceased | BOOLEAN | Default FALSE |
| birthdate | DATE | |
| extra_data | JSONB | Anything without its own column |
| created_date | TIMESTAMP | Default NOW() |
| last_contact | TIMESTAMP | |

### `emails` — Contact Info (1-to-many)

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| email | TEXT, UNIQUE per person |
| email_type | primary, alt, work |
| holehe_status | NULL | valid | invalid | error |
| source | Where it came from (msv, manual, scraped) |
| created_at | |

### `phones` — Call Info

| Column | Purpose |
|--------|---------|
| person_id (FK) | |
| phone | TEXT |
| phone_type | mobile, home, work |
| last_tried | TIMESTAMP |
| created_at | |

### `addresses` — Location History

| Column | Purpose |
|--------|---------|
| person_id (FK) | |
| street, city, state, zip, country | |
| address_type | home, work, mailing |
| created_at | |

### `urls` — Web Presence

| Column | Purpose |
|--------|---------|
| person_id (FK) | |
| url | TEXT |
| url_type | website, blog, linkedin, facebook, news_article |
| title | Page title (if fetched) |
| source | searxng, maigret, manual |
| last_checked, is_active | |
| created_at | |

### `social_profiles` — Platform Presence

| Column | Purpose |
|--------|---------|
| person_id (FK) | |
| platform | instagram, twitter, youtube, facebook, linkedin, tiktok |
| profile_url, handle, username | |
| followers, following | Counts |
| bio | TEXT |
| last_scraped | TIMESTAMP |
| created_at | |

### `bios` — Biography

| Column | Purpose |
|--------|---------|
| person_id (FK) | |
| bio_text | TEXT (full biography) |
| source | msv_llm, manual, scraped, searxng |
| summary | Short version for quick reference |
| confidence | SMALLINT (0-100) |
| created_at, updated_at | |

### `connections` — Relatives, Survivors, Acquaintances

| Column | Purpose |
|--------|---------|
| person_id (FK) | The person they're connected TO |
| connected_name | Name as found (no label needed) |
| connected_person_id (FK, NULL) | If they have their own people record |
| source | msv, obituary, maigret, manual |
| notes | TEXT |
| created_at | |

Deceased person goes in `people` with `deceased = true`. Each survivor name goes in `connections` linked to the deceased. When MSV enriches a survivor, they get their own `people` record and `connected_person_id` bridges the two.

### `conversations` — Every Interaction

| Column | Purpose |
|--------|---------|
| person_id (FK) | |
| channel | email, phone, text, whatsapp, in_person, zoom, virtual |
| direction | outbound, inbound |
| subject, body, summary | |
| sentiment | positive, neutral, negative, curious, interested |
| conversation_date | TIMESTAMP |
| duration_minutes | For calls/meetings |
| follow_up_needed, follow_up_date | |
| metadata | JSONB (email_id, phone_id, platform, etc.) |
| created_at | |

### `tasks` — Work Items

| Column | Purpose |
|--------|---------|
| person_id (FK) | |
| task_type | send_invite, follow_up, social_scrape, manual_call, research, msv_enrich |
| event_date | '2026-06-24' — campaign event |
| due_date | TIMESTAMP |
| status | pending, completed, skipped, failed |
| priority | SMALLINT (1-10) |
| assigned_to | Agent name or 'human' |
| notes | TEXT |
| created_at, completed_at | |

### `email_tracking` — Send/Open/Bounce/Reply/Click

| Column | Purpose |
|--------|---------|
| email_id (FK → emails.id) | |
| person_id (FK → people.id) | |
| event_type | sent, opened, bounced, replied, unsubscribed, clicked |
| event_date | '2026-06-24' — campaign date |
| source | Campaign name or tool name |
| ip_address, user_agent | From the tracking pixel |
| metadata | JSONB (campaign, city, token, etc.) |
| created_at | |

## How It Flows

1. **Scraper** finds a name → INSERT into `people` with whatever fragment exists
2. **Feeder** creates `tasks` with `task_type='msv_enrich'`, `status='pending'`
3. **MSV** picks pending tasks → processes person → writes to `emails`, `phones`, `connections`
4. **Scorer** updates `lead_score`, tags with health interests
5. **Sender** finds people with `lead_score > 40` AND emails → creates `task_type='send_invite'`
6. **Tracker** logs every send/open/bounce/reply to `email_tracking`
7. If opened → `tasks` gets `task_type='follow_up'`, `due_date = day_after_event`
8. **Followup sender** picks those tasks → sends personalized followup
9. **If they reply** → `conversations` gets the exchange, `tasks` may get `task_type='manual_call'`

## Rules for Agents

1. INSERT first, enrich later. A name with no email is still a valid person record.
2. Each tool checks its own status before claiming work. `msv_result = 'not_found'` means MSV already tried — don't re-process.
3. Write what you find, read what you need. Don't touch columns that aren't yours.
4. `extra_data` JSONB is for anything that doesn't have a column yet. Don't create new tables for one-off data.
5. `tags TEXT[]` is for classification. `sources TEXT[]` is for provenance. Keep them separate.
