# public.people_people Schema (Nov 10 2026)

**Database:** `people_unified`, **Schema:** `public`

## Schema
```
id         | integer (PK)
first_name | varchar(100)
last_name  | varchar(100)
full_name  | varchar(200)
city       | varchar(100)
state      | char(2)
created_at | timestamp
```

NO email, phone, address, occupation columns. Enrichment lives in separate tables.

## Enrichment Tables
- `public.people_emails` — id, person_id, email, email_type (53 rows for 47 people)
- `public.people_occupations` — id, person_id, occupation, inferred, created_at (64 rows for 47 people)
- `people.addresses` — id, person_id, street, city, state, zip, country, address_type (3.7M rows, FK on person_id)
- `people.phones` — id, person_id, phone, phone_type, last_tried, created_at, source (20.8M rows, FK on person_id)
- `people.social_profiles` — id, person_id, platform, profile_url, handle, username, followers, bio, last_scraped, etc. (110K rows, FK on person_id)

## Current State (Nov 10 2026)
- 47 unique people, 53 rows (8 duplicate names)
- 100% email coverage (53 emails)
- 100% occupation coverage (64 records, ALL inferred=true)
- 0% phone coverage
- 0% address coverage
- 0% social_profiles coverage

## Duplicate People Detected
Andrew Karl, Arthur Hoffman, Beth Giles, Mackenzie May, Mason Mayer, Nargotra Neha9, Nicholas Hoffman, Tess Slagle — each appears twice with separate IDs and different emails.

## Secondary Brain Schema (people_unived.public)
```
id            | integer (PK)
topic         | text
category      | text
content       | text
confidence    | text
source        | text
verification  | text
confirmed_at  | timestamp
expires_at    | timestamp
tags          | ARRAY
session_id    | text
```
(Only 1 active entry as of Nov 10)

## Knowledge Bridge Schema (people_unified.public)
```
id           | integer (PK)
agent_name   | text (NOT NULL)
intel_type   | text (NOT NULL)
severity     | text (NOT NULL, default 'info')
title        | text (NOT NULL)
summary      | text
full_report  | text
source_urls  | text[]
raw_data     | jsonb
processed_at | timestamp (default now())
```