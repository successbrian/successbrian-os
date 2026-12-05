# people_unified Ingestion Pattern

Schema: `people` schema in `people_unified` database.
Host: localhost, port 5432. Access via `sudo -u postgres psql -d people_unified`.

## Core Principle

people_unified is a **normalized CRM** with a central `people.people` table and child tables for all supporting data via FK. Unlike `leads_db.public.leads` (flat table with JSONB), people_unified stores every data type in its own table with proper constraints and indexes.

## Target Tables

| Table | Purpose | Insert Pattern |
|-------|---------|---------------|
| `people.people` | Core person record | Single INSERT RETURNING id |
| `people.emails` | Normalized emails | INSERT with person_id FK |
| `people.phones` | Normalized phones | INSERT with person_id FK |
| `people.social_profiles` | Social media links | One row per platform per person |
| `people.mlm_affiliations` | MLM company ties | Company, role, source, notes |
| `people.bios` | Bio/notes text | bio_text, source |
| `people.urls` | URLs/websites | url, url_type, source |
| `people.personal_connections` | Person-to-person links | Connected name, notes |
| `people.tasks` | Enrichment task queue | task_type, priority, assigned_to, notes |

## Insert Order

1. **INSERT into people.people** → get person_id from RETURNING
2. **INSERT into people.emails** — use person_id
3. **INSERT into people.phones** — use person_id
4. **INSERT into people.social_profiles** — one per platform (instagram, twitter, youtube, etc.)
5. **INSERT into people.mlm_affiliations** — e.g. company='Sipology', role='follower'
6. **INSERT into people.bios** — notes/enrichment text
7. **INSERT into people.urls** — e.g. Instagram profile URL
8. **INSERT into people.personal_connections** — e.g. connection to Sipology brand
9. **INSERT into people.tasks** — pending enrichment tasks

## SQL Pattern

```sql
-- Insert person (returns id)
INSERT INTO people.people (first_name, last_name, source, primary_email, lead_score, tags, status)
VALUES ('First', 'Last', 'instagram_sipology_followers', 'email@example.com', 20,
        '{sipology_follower,ugc_creator}'::text[],
        CASE WHEN 20 >= 20 THEN 'prospect' ELSE 'suspect' END)
RETURNING id;

-- Insert child records using the returned id
INSERT INTO people.emails (person_id, email, email_type, source)
VALUES (PID, 'email@example.com', 'primary', 'instagram_sipology_followers');

INSERT INTO people.phones (person_id, phone, phone_type)
VALUES (PID, '5551234567', 'mobile');

INSERT INTO people.social_profiles (person_id, platform, profile_url, handle, username)
VALUES (PID, 'instagram', 'https://www.instagram.com/handle/', 'handle', 'Display Name');

INSERT INTO people.mlm_affiliations (person_id, company, role, source, notes)
VALUES (PID, 'Sipology', 'social_follower', 'instagram_sipology_followers',
        'Discovered from Sipology Instagram follower list');

INSERT INTO people.bios (person_id, bio_text, source)
VALUES (PID, 'Enrichment notes here', 'instagram_sipology_followers');

INSERT INTO people.urls (person_id, url, url_type, source)
VALUES (PID, 'https://www.instagram.com/handle/', 'instagram_profile', 'instagram_sipology_followers');

INSERT INTO people.personal_connections (person_id, connected_name, source, notes)
VALUES (PID, 'Sipology', 'instagram_sipology_followers', 'Follows @sipology on Instagram');
```

## Task Creation Pattern

When inserting person records, also create pending tasks for enrichment work not yet done:

```sql
INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
VALUES (PID, 'msv_lookup', 8, 'altair', 'Run MSV lookup on Name for phones and emails');

INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
VALUES (PID, 'maigret_deep', 6, 'maigret_enricher', 'Retry maigret --top-sites 100 on Name');

INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
VALUES (PID, 'holehe_check', 7, 'altair', 'Run holehe on email@example.com');

INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
VALUES (PID, 'searxng_name_search', 5, 'altair', 'Search Name on SearXNG for LinkedIn/portfolio/blog');

INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
VALUES (PID, 'instagram_bio_scrape', 4, 'ig_daemon', 'Scrape IG bio for Name (after block lifts)');
```

## Task Priority Scale

| Priority | Meaning |
|----------|---------|
| 8 | Immediate — MSV lookup (highest value) |
| 7 | High — Holehe email verification |
| 6 | Medium-High — Maigret deep retry |
| 5 | Medium — SearXNG name search |
| 4 | Low — Instagram bio scrape (blocked) |

## Task Types

| task_type | assigned_to | When to create |
|-----------|-------------|----------------|
| msv_lookup | altair | For leads with confirmed real names, score < 20 |
| maigret_deep | maigret_enricher | For leads with score=10 (minimal maigret results) |
| holehe_check | altair | For leads with emails |
| searxng_name_search | altair | For leads with real names |
| instagram_bio_scrape | ig_daemon | For all leads (waiting on IG cooldown) |

## Pitfalls

- **PL/pgSQL DO block task duplication**: Do NOT generate tasks inside a FOR loop with `INSERT ... SELECT id FROM people.people WHERE ...` referencing the loop variable. This causes N^2 duplication. Always use explicit `INSERT ... VALUES (PID, ...)` with the person_id directly.

- **Table ownership**: When inserting as `sudo -u postgres`, the table owner is `postgres`. If `gamma_fleet` needs to insert later, it must be granted permissions.

- **Array tagging**: Use PostgreSQL array syntax `'{tag1,tag2}'::text[]` for tags and mlm_companies columns. Empty array = `'{}'::text[]`.

- **Status values are constrained**: Check constraints on people.people enforce status IN ('suspect','prospect','customer','downline','upline','crossline','vendor','other'). Must match one of these.
