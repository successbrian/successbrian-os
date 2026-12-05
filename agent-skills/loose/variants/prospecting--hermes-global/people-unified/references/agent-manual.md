# UNIFIED PEOPLE DATABASE — Agent Operating Manual

## THE RULES (read these first)

1. **One database: `people_unified`**
2. **One schema: `people`**
3. **All 14 tables already exist — do NOT create new ones**
4. **No Redis. No queues. No external caches.**
5. **Set a flag. Do your work. Post results. Move the flag.**
6. **Never re-process what's already been tried.**

---

## CONNECTION INFO

**Database:** `people_unified` on k11-alpha (localhost)
**Schema:** `people`
**User:** `successbrian` (via Unix socket)
**Host:** `/var/run/postgresql`

```python
import psycopg2
conn = psycopg2.connect(
    host="/var/run/postgresql",
    dbname="people_unified",
    user="successbrian"
)
```

---

## THE TABLES (all 14)

### CORE IDENTITY

#### `people.people` — one row per person

| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | Unique ID |
| first_name | TEXT | |
| last_name | TEXT | |
| status | TEXT | suspect, prospect, customer, downline, upline, crossline, vendor, other |
| source | TEXT | Origin — frazer_cms, npi_provider, church_pastor, instagram, etc. |
| sources | TEXT[] | Full provenance chain |
| city | TEXT | |
| state | TEXT | |
| country | TEXT | Default 'US' |
| birthdate | DATE | |
| deceased | BOOLEAN | Default FALSE |
| occupation | TEXT | |
| smoker | BOOLEAN | |
| diabetic | BOOLEAN | |
| weightloss | BOOLEAN | |
| pain | BOOLEAN | |
| interests | TEXT[] | e.g. {'health','wellness','nutrition'} |
| primary_email | TEXT | Shortcut to best-known email |
| whatsapp | TEXT | |
| lead_score | SMALLINT | 00-99 |
| mlm_companies | TEXT[] | e.g. {'Sipology','Amway'} |
| tags | TEXT[] | Flexible labels |
| extra_data | JSONB | Odd fragments, tool outputs, anything without a column |
| msv_date | TIMESTAMP | Last MSV enrichment |
| msv_result | TEXT | found, not_found, error |
| maigret_date | TIMESTAMP | Last maigret scan |
| maigret_result | TEXT | found, not_found, error |
| searxng_date | TIMESTAMP | Last searxng scan |
| searxng_result | TEXT | found, not_found, error |
| person_uuid | UUID | For backward compatibility with old system |
| created_date | TIMESTAMP | Default NOW() |
| last_contact | TIMESTAMP | |

### CONTACT METHODS

#### `people.emails` — one row per email address

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| email | The address |
| email_type | primary, alt, work |
| holehe_status | valid, invalid, error |
| source | msv, manual, scraped |

**Rule:** One person can have many emails. Each email is verified independently.

#### `people.phones`

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| phone | Phone number |
| phone_type | mobile, home, work |

#### `people.addresses`

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| street, city, state, zip, country | Location |
| address_type | home, work, mailing |

### DIGITAL PRESENCE

#### `people.social_profiles`

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| platform | instagram, twitter, youtube, facebook, linkedin, tiktok |
| profile_url | Full URL |
| handle | @username |
| username | Raw username |
| followers, following | Counts |
| bio | Profile description |
| last_scraped | When we last checked |

#### `people.urls`

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| url | Full URL |
| url_type | website, blog, linkedin, news_article |
| title | Page title |
| is_active | Boolean |

### BIOGRAPHICAL

#### `people.bios`

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| bio_text | Full biography |
| summary | Short version |
| source | msv_llm, manual, scraped |

### AFFILIATIONS

#### `people.mlm_affiliations`

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| company | Sipology, Amway, Herbalife, etc. |
| role | distributor, consultant, ambassador |
| date_joined, date_left | When they were in |
| is_current | Boolean |
| rank | Title within the company |
| source | How we found out |

### CONNECTIONS

#### `people.social_connections` — who they follow online

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| platform | instagram, twitter |
| connection_name | Display name |
| connection_handle | @username |
| relation_type | follower, following, mutual |

#### `people.personal_connections` — relatives, survivors

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| connected_name | Name as found |
| connected_person_id | Links to people.id if they have a record |
| source | msv, obituary, manual |

### PIPELINES & WORK

#### `people.pipelines` — their status per opportunity

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| pipeline | oliabo_edina, level, got_backup, etc. |
| status | suspect, prospect, customer, downline, closed_won, closed_lost |
| city, state, country | Context for this specific pipeline |
| email_id (FK) | Best email to use for this pipeline |
| phone_id (FK) | Best phone to use |
| preferred_contact | email, phone, whatsapp, text |
| lead_score | Score specific to this pipeline |
| date_entered, date_exited | Timeline |
| exited_reason | not_interested, competitor, moved, etc. |

#### `people.tasks` — work items

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| task_type | send_invite, follow_up, msv_enrich, social_scrape, manual_call |
| event_date | '2026-06-24' |
| due_date | When to do it by |
| status | pending, completed, skipped, failed |
| priority | 1-10 |
| assigned_to | Agent name or 'human' |
| notes | Free text |

### COMMUNICATIONS

#### `people.conversations` — every interaction

| Column | Purpose |
|--------|---------|
| person_id (FK) | Links to people.id |
| channel | email, phone, text, whatsapp, in_person, zoom |
| direction | outbound, inbound |
| subject, body, summary | Content |
| sentiment | positive, neutral, negative, curious |
| follow_up_needed | Boolean |

#### `people.email_tracking` — send events

| Column | Purpose |
|--------|---------|
| email_id (FK) | Links to people.emails.id |
| person_id (FK) | Links to people.id |
| event_type | sent, opened, bounced, replied, unsubscribed |
| event_date | Campaign date |
| metadata | JSONB — extra context |

---

## WORKFLOW: How Agents Should Operate

### PRINCIPLE: Flag-Driven Processing

```
1. INSERT a TASK into people.tasks
2. Claim it: UPDATE tasks SET status='processing', assigned_to='your_name'
3. Do your work
4. Post results to the appropriate table
5. Mark task complete: UPDATE tasks SET status='completed'

NEVER skip step 2 (claiming).
NEVER process a task with status='completed'.
NEVER use Redis, queues, or external systems.
```

### WORKFLOW A: Ingesting New Leads (Scrapers)

```
1. INSERT into people.people with whatever you found
   - At minimum: first_name, last_name, source, city, state
   - At most: everything you know
   - Use extra_data JSONB for anything without a column

2. If you also found emails → INSERT into people.emails
3. If you found phones → INSERT into people.phones
4. If you found social handles → INSERT into people.social_profiles
5. If you found biographical info → INSERT into people.bios
6. If you found relatives → INSERT into people.personal_connections

7. INSERT a task: people.tasks (task_type='msv_enrich', person_id=X)
   Only if the person has at least first_name + last_name
```

### WORKFLOW B: MSV Enrichment

```
1. QUERY for tasks: 
   SELECT * FROM people.tasks 
   WHERE task_type='msv_enrich' AND status='pending'
   ORDER BY priority DESC, due_date ASC
   LIMIT 10 FOR UPDATE SKIP LOCKED

2. CLAIM each task: UPDATE tasks SET status='processing', assigned_to='msv_scraper_1'

3. DO MSV lookup for that person's name
   - Use first_name + last_name from people.people

4. POST results:
   - Found emails → INSERT into people.emails
   - Found phones → INSERT into people.phones
   - Found addresses → INSERT into people.addresses
   - Found relatives → INSERT into people.personal_connections
   - Found social profiles → INSERT into people.social_profiles
   - Update people.lead_score if MSV returns a score
   - Update people.msv_date = NOW(), people.msv_result = 'found'

5. If NOTHING found:
   - Update people.msv_date = NOW(), people.msv_result = 'not_found'
   - This prevents re-processing by other agents

6. MARK task complete: UPDATE tasks SET status='completed'
```

### WORKFLOW C: Enrichment via maigret, SearXNG, holehe

Same pattern as MSV but with different flags:

```
maigret:
  1. Claim tasks WHERE task_type='social_enrich' AND status='pending'
  2. Run maigret on first_name + last_name
  3. INSERT found profiles into people.social_profiles
  4. UPDATE people.maigret_date, people.maigret_result

SearXNG:
  1. Claim tasks WHERE task_type='web_search' AND status='pending'
  2. Search name + city
  3. INSERT found URLs into people.urls
  4. INSERT bio data into people.bios
  5. UPDATE people.searxng_date, people.searxng_result

Holehe:
  1. QUERY people.emails WHERE holehe_status IS NULL
  2. Run holehe on the email
  3. UPDATE people.emails SET holehe_status = 'valid'|'invalid'
```

### WORKFLOW D: Sending Invitations

```
1. QUERY for people to invite:
   SELECT p.*, e.email
   FROM people.people p
   JOIN people.emails e ON e.person_id = p.id
   JOIN people.pipelines pi ON pi.person_id = p.id
   WHERE pi.pipeline = 'oliabo_edina'
     AND pi.status IN ('suspect','prospect')
     AND pi.lead_score >= 40
     AND p.primary_email IS NOT NULL
     AND NOT EXISTS (
       SELECT 1 FROM people.email_tracking et 
       WHERE et.person_id = p.id AND et.event_type = 'sent'
         AND et.event_date = '2026-06-24'
     )
   ORDER BY pi.lead_score DESC
   LIMIT 250

2. Send invitation email with tracking pixel:
   http://successbrianvps.com:7777/{pipeline}?open={MMDD}{email_id}

3. LOG send:
   INSERT INTO people.email_tracking (email_id, person_id, event_type, event_date, source)
   VALUES (e.id, p.id, 'sent', '2026-06-24', 'oliabo_edina_sender')

4. UPDATE pipeline status: UPDATE people.pipelines SET status='suspect'
```

### WORKFLOW E: Tracking Opens

```
1. TRACKER runs on node zero, port 7070
2. URL: http://successbrianvps.com:7777/{city}?open={MMDD}{email_id}

3. On GET request:
   - Parse {city} from path
   - Parse {MMDD} + {email_id} from ?open= parameter
   - LOOKUP email_id in people.emails
   - INSERT into people.email_tracking:
     (email_id, person_id, event_type='opened', 
      event_date=MMDD, metadata=JSONB with ip, user_agent, city)

4. TRACKER NEVER creates new people or tables.
5. TRACKER only logs events.
```

### WORKFLOW F: Day-After Followup

```
1. QUERY people who OPENED yesterday's email:
   SELECT DISTINCT p.id, p.first_name, e.email
   FROM people.email_tracking et
   JOIN people.emails e ON e.id = et.email_id
   JOIN people.people p ON p.id = e.person_id
   WHERE et.event_type = 'opened'
     AND et.event_date = '2026-06-24'
     AND NOT EXISTS (
       SELECT 1 FROM people.conversations c
       WHERE c.person_id = p.id AND c.direction = 'outbound'
         AND c.channel = 'email' AND c.created_at::date = '2026-06-25'
     )

2. SEND followup email signed as "Meghan, Brian Lathe's AI Assistant"
3. LOG conversation:
   INSERT INTO people.conversations 
   (person_id, channel, direction, subject, body, created_at)

4. If they reply → INSERT into people.conversations with direction='inbound'
5. Then ANSWER their question (business only)
6. Then ASK qualification questions (health goals, product interest, call?)
7. Update people.interests, diabetic/weightloss/pain flags based on reply
```

### WORKFLOW G: Checking What Work Needs Doing

Any agent at any time can check:

```sql
-- How many pending tasks do I have?
SELECT task_type, COUNT(*) FROM people.tasks 
WHERE status = 'pending' AND assigned_to = 'oliabo-edina'
GROUP BY task_type;

-- What tasks are available for anyone?
SELECT task_type, COUNT(*) FROM people.tasks 
WHERE status = 'pending' AND assigned_to IS NULL
GROUP BY task_type;

-- How many people still need MSV enrichment?
SELECT COUNT(*) FROM people.people 
WHERE msv_date IS NULL AND msv_result IS NULL
  AND first_name IS NOT NULL AND last_name IS NOT NULL;

-- How many unverified emails?
SELECT COUNT(*) FROM people.emails WHERE holehe_status IS NULL;

-- How many invites sent today?
SELECT COUNT(*) FROM people.email_tracking 
WHERE event_type = 'sent' AND event_date = '2026-06-24';
```

---

## WHAT IS FORBIDDEN

❌ **Creating new tables** — All 14 tables already exist. Use `extra_data JSONB` for anything that doesn't fit.

❌ **Using Redis** — No queues, no caches, no external state. Status is in the database.

❌ **Creating duplicate databases** — `people_unified` is the only database for people data.

❌ **Re-processing** — Always check the status flag before working on something. If `msv_result = 'not_found'`, don't try MSV again.

❌ **Orphan records** — Every email, phone, social profile must link to a valid `people.people` record via `person_id`.

---

## GEOGRAPHY TAGGING (via tags array)

Geography is stored as tags in the `tags TEXT[]` column with a `geo:` prefix.
**No separate columns for each city.** The GIN index on tags handles everything.

### Convention: `geo:{city}_{radius}`

```sql
'geo:edina_25mi'    -- within 25 miles of Edina, MN
'geo:chicago_25mi'  -- within 25 miles of Chicago, IL  
'geo:nashville_25mi' -- within 25 miles of Nashville, TN
```

### How to tag a new city

```sql
-- One-time: tag everyone in the area
UPDATE people.people 
SET tags = array_append(tags, 'geo:chicago_25mi')
WHERE state = 'IL'
  AND city ILIKE ANY(ARRAY['chicago%','evanston%','oak park%'])
  AND NOT ('geo:chicago_25mi' = ANY(tags));
```

### How to query by geography

```sql
-- Gamma: find Edina-area people who need enrichment
SELECT * FROM people.people 
WHERE 'geo:edina_25mi' = ANY(tags)
  AND msv_date IS NULL;

-- Scout: find enriched people ready to invite
SELECT p.*, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE 'geo:edina_25mi' = ANY(tags)
  AND p.msv_result = 'found'
  AND p.lead_score >= 40;
```

### Rules
- **Geography tags are permanent.** Never remove them.
- They describe **where someone is**, not what's been done to them.
- Status fields (`msv_date`, `msv_result`) track processing progress.
- Never confuse **where someone is** with **what's been done to them**.
- Adding a geo tag for a new city requires **zero schema changes**.

---

## QUICK REFERENCE

```sql
-- Insert a new person (minimum)
INSERT INTO people.people (first_name, last_name, source, city, state)
VALUES ('John', 'Smith', 'instagram_scrape', 'Edina', 'MN');

-- Add an email for them
INSERT INTO people.emails (person_id, email, source)
VALUES (42, 'john@email.com', 'manual');

-- Create a task
INSERT INTO people.tasks (person_id, task_type, due_date, priority)
VALUES (42, 'msv_enrich', '2026-06-12', 5);

-- Claim and process a task (in a transaction)
BEGIN;
UPDATE people.tasks SET status='processing', assigned_to='oliabo-edina'
WHERE id = 123 AND status='pending';
-- ... do work ...
UPDATE people.people SET msv_date=NOW(), msv_result='found' WHERE id=42;
COMMIT;

-- Check what you should work on next
SELECT t.id, p.first_name, p.last_name, p.city, t.task_type, t.priority
FROM people.tasks t
JOIN people.people p ON p.id = t.person_id
WHERE t.status = 'pending' AND (t.assigned_to IS NULL OR t.assigned_to = 'oliabo-edina')
ORDER BY t.priority DESC, t.due_date ASC
LIMIT 10;
```
