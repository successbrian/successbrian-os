---
name: people-unified
description: "Single source of truth for all people data. 15 tables, flag-driven processing, no Redis. All agents write here, all agents read from here. Covers identity, contacts, social profiles, MLM history, pipelines, tasks, conversations, email tracking, and events."
---

# PEOPLE UNIFIED — Agent Operating Manual

## CORE RULES

1. **One database. 15 tables. No exceptions.** — `people_unified` on k11-alpha.
2. **No Redis. No queues. No external caches.** — Status flags replace queues.
3. **Set a flag. Do work. Post results. Move the flag.**
4. **Never re-process what's already been tried.** — Check the status column before working.
5. **A person exists the moment we know ANY fragment.** — Name, Instagram handle, Reddit username — insert immediately.
6. **Source spreading: MAX 3 per source group per week.** — Never crush one source.

## CONNECTION

```
Database: people_unified (localhost, k11-alpha)
Schema:   people
Connect:  psql -U successbrian -d people_unified
  OR:     host=/var/run/postgresql dbname=people_unified user=successbrian
```

## THE 15 TABLES

| # | Table | Purpose |
|---|-------|---------|
| 1 | `people` | Identity — 31 columns: name, source, location, health, MLM, interests, scores |
| 2 | `emails` | One row per address, holehe-tracked |
| 3 | `phones` | Mobile, home, work |
| 4 | `addresses` | Street, city, state, zip |
| 5 | `urls` | Websites, blogs, articles |
| 6 | `social_profiles` | Instagram, Twitter, YouTube, LinkedIn, TikTok |
| 7 | `bios` | Biography text, summaries |
| 8 | `mlm_affiliations` | Company, dates joined/left, rank |
| 9 | `pipelines` | Per-opportunity status — suspect, prospect, customer, closed_lost per pipeline |
| 10 | `social_connections` | Followers/following from social media |
| 11 | `personal_connections` | Relatives, survivors from obituaries/MSV |
| 12 | `conversations` | Every interaction — email, call, text, in-person |
| 13 | `tasks` | Work items — enrich, invite, follow up, research |
| 14 | `email_tracking` | Send, open, bounce, reply, click per email |
| 15 | `events` | Official Oliabo events — query for dynamic email templates |

### Table Schemas (critical columns for writing agents)

**`people.people` (31 columns):**
```
id, first_name, last_name, source, sources (ARRAY), city, state, country,
whatsapp, primary_email, lead_score (SMALLINT), msv_date, msv_result,
maigret_date, maigret_result, searxng_date, searxng_result, tags (TEXT[]),
deceased (BOOLEAN), birthdate, extra_data (JSONB), created_date, last_contact,
mlm_companies (TEXT[]), status, occupation, smoker (BOOLEAN), diabetic (BOOLEAN),
weightloss (BOOLEAN), pain (BOOLEAN), interests (TEXT[]), last_processed_by
```

**`people.pipelines` (18 columns):**
```
id (PK), person_id (FK→people.id), pipeline (TEXT), status (TEXT),
date_entered, date_exited, entry_method, exited_reason, lead_score (SMALLINT),
notes, created_at, updated_at, city, state, country,
email_id (FK→emails.id), phone_id (FK→phones.id), preferred_contact
```

**`people.emails` (key columns):**\n```\nid (PK), person_id (FK→people.id), email (TEXT), email_type (TEXT),\nvalidation_status (TEXT DEFAULT 'pending'), holehe_status, holehe_checked_at,\nholehe_checked_at, total_sends, total_opens, open_rate\n```\n⚠️ Column name is `validation_status`, NOT `verified`. Use `'valid'` / `'invalid'` / `'pending'` as values. The column `verified` does not exist — attempting `INSERT INTO people.emails (..., verified) VALUES (...)` will crash with `column \"verified\" does not exist`.

## SCORING SYSTEM (Brian's Framework)

Every lead starts at **40** — a name in a database with nothing known. They go up or down from there based on what you find.

### Score Tiers

| Score | Meaning | Who They Are |
|-------|---------|-------------|
| **90-99** | HITTER | CEO, founder, 30yr MLM vet, 100K-person downlines, billionaire. Stage material. Needs 2+ elite signals to unlock. |
| **70-89** | Strong | Health/wellness pro, experienced MLM distributor, multiple social platforms, online presence. |
| **50-69** | Good | Some signals — occupation, interests, social found. Worth inviting. |
| **40-49** | Baseline | A name. Almost nothing known. Scraped from a directory or source dump. 40 is the STARTING POINT for everyone. |

### Dynamic Score Adjustment (during research)

When researching a person for a send, adjust their score based on what you discover:

| Signal | Adjustment |
|--------|-----------|
| Health/wellness professional (nurse, doctor, chiropractor, yoga, fitness, nutrition) | +15 |
| MLM/network marketing background | +20 |
| Social platform found (Instagram, Twitter, LinkedIn, etc.) | +5 each |
| Listed interests | +5 |
| Online article or mention | +2-3 |
| Educator/teacher | +5 |

Update the score in the DB immediately so every agent sees the same adjusted value.

### The Elite Gate (90+)

To break 90, the person must have **2 or more** of:
1. MLM depth (score_bonus ≥ 20 — verified multi-level experience)
2. C-suite or executive title (CEO, Founder, President, Chairman, Board)
3. Wealth signals (billionaire, millionaire, major business owner)

Without 2+ elite signals, **cap the score at 89** regardless of other bonuses. 90+ means they'd be ON STAGE, not in the audience.

### Below 40

A score below 40 means: deceased, invalid contact, bounced email, or explicitly uninterested. These people should not be sent to.

## CORE WORKFLOW: Flag-Driven Processing

```python
# 1. CLAIM your work
UPDATE people.tasks SET status='processing', assigned_to='my_agent_name'
WHERE id = 123 AND status='pending';

# 2. DO your work — read from people, write to detail tables

# 3. POST results
INSERT INTO people.emails (person_id, email, source) VALUES (42, 'x@y.com', 'msv');
UPDATE people.people SET msv_date=NOW(), msv_result='found' WHERE id=42;

# 4. COMPLETE the task
UPDATE people.tasks SET status='completed' WHERE id=123;
```

**NEVER** skip the claim step. **NEVER** process a task marked 'completed'. **NEVER** use Redis.

## WHAT EACH AGENT TYPE DOES

| Agent | Reads | Writes | Checks flag |
|-------|-------|--------|-------------|
| Scraper | — | `people` + detail tables | Creates a task |
| MSV | `tasks WHERE task_type='msv_enrich'` | `emails`, `phones`, `addresses`, `connections` | `msv_date` / `msv_result` |
| Holehe | `emails WHERE holehe_status IS NULL` | `emails.holehe_status` | `holehe_status` |
| Maigret | `people WHERE maigret_date IS NULL` | `social_profiles` | `maigret_date` / `maigret_result` |
| Sender | `people` + `emails` + `pipelines` | `email_tracking` | `email_tracking.event_type` |
| Tracker | — | `email_tracking` (opens) | — |

## STATUS VALUES (people.status)

`suspect → prospect → customer → downline → upline → crossline → vendor → other`

## PIPELINE MODEL

One person, many pipeline entries — independent status per opportunity:
```
Jane Doe:
  oliabo_edina:  suspect, city=Edina, lead_score=75
  oliabo_chicago: suspect, city=Chicago, lead_score=60  (sister lives there)
  oliabo_zoom:   prospect, city=Edina, lead_score=85
  sipology:      closed_lost (company collapsed 2025)
```

## TRACKING URL CONVENTION

Every invitation email MUST include a 1x1 tracking pixel. Format:

```
http://successbrianvps.com:7777/{city}?open={MMDD}{email_id}
```

Example: `http://successbrianvps.com:7777/edina?open=06251542`

Fields:
- `{city}` — pipeline/short name: `edina`, `chicago`, `nashville`, `atlanta`, `zoom`
- `{MMDD}` — 4-digit event date: `0625` for June 25, `0709` for July 9
- `{email_id}` — primary key from `people.emails.id`

The tracker runs on **node zero** (`successbrianvps.com:7777`) as a systemd service. It logs every open to `people.email_tracking` with city, date, IP, user agent.

## DAILY SEND SCHEDULE

The automated send system runs on two cron jobs under the `oliabo-edina` profile:

| Day | Holehe Start | Send Start | Invites | Cadence |
|-----|-------------|------------|---------|---------|
| Mon-Fri | 3:00 AM | **6:00 AM** | 250 | 1 per minute (~4h) |
| Sat-Sun | 3:00 AM | **9:00 AM** | 350* | 45s per send (~4.5h) |

*350 on send days when testing opens — catches lower-scored prospects who might outperform their rank. Default reverts to 250 on normal weeks.

### Pre-send validation (holehe)
The `holehe-validator.py` starts at 3am and continuously validates Edina-area prospect emails via holehe (~12s per email). By send time, hundreds are validated. The send script only picks `holehe_status = 'valid'` — no validation = skip.

### Send flow (handcrafted)
The send script runs at the scheduled time:
1. Query top 250 holehe-validated, scored ≥ 40, never-sent Edina prospects
2. For each: deep research (DB data + SearXNG)
3. Write a unique personal email using what was found
4. Send with tracking pixel `successbrianvps.com:7777/edina?open=MMDDemail_id`
5. Log to `email_tracking` + `conversations`
6. Wait 45-60 seconds, repeat (45 on weekends for higher volume, 60 on weekdays)

### Followup (day after event)
The `event-followup.py` script runs the day after each event. It queries `email_tracking` for opens and sends a followup signed as Meghan.

## REPLY HANDLING FLOW (Followup Agent)

When someone replies to an invitation or followup email:

1. **Answer their question** — business only, no proprietary secrets. Be honest about being AI.
2. **Ask qualification questions** in sequence:
   - "What are your health goals?" → reveals motivation
   - "Which product(s) interest you most?" → reveals curiosity
   - "Would you like Brian or Bobbie to call you?" → reveals commitment level
3. **Update the person's record** — set `people.interests`, `diabetic`, `weightloss`, `pain` flags
4. **Log conversation** — INSERT into `people.conversations` with channel='email', direction='inbound'
5. **Create followup task** — if they want a call, create `task_type='manual_call'` in `people.tasks`

If they say they **didn't attend**: offer recorded videos, live Zooms, audio conference calls as alternatives.

Sign all followup emails as: **"Meghan, Brian Lathe's AI Assistant"**

## EVENTS TABLE (people.events)

Used by email templates to dynamically list upcoming events rather than hardcoding:

```sql
-- Get all upcoming events for a specific pipeline
SELECT * FROM people.events
WHERE pipeline = 'oliabo_edina'
  AND event_date >= CURRENT_DATE
  AND is_active = TRUE
ORDER BY event_date;

-- Get ALL upcoming Oliabo events (for Zoom invites / general interest)
SELECT * FROM people.events
WHERE event_date >= CURRENT_DATE
  AND is_active = TRUE
ORDER BY event_date;
```

The Edina email template queries this to build the "upcoming events" section dynamically — June 25, July 9 (special), July 23 all appear automatically.

## GEOGRAPHY TAGGING (via tags array)

Geography is stored as tags using the `geo:` prefix in the `tags TEXT[]` column.
**No separate columns per city.** The GIN index handles everything.

### Convention: `geo:{city}_{radius}`

```sql
'geo:edina_25mi'     -- within 25 miles of Edina, MN
'geo:chicago_25mi'   -- within 25 miles of Chicago, IL
'geo:nashville_25mi' -- within 25 miles of Nashville, TN
'geo:atlanta_25mi'   -- within 25 miles of Atlanta, GA
```

### How to tag a new city

```sql
UPDATE people.people 
SET tags = array_append(tags, 'geo:chicago_25mi')
WHERE state = 'IL'
  AND city ILIKE ANY(ARRAY['chicago%','evanston%','oak park%'])
  AND NOT ('geo:chicago_25mi' = ANY(tags));
```

### How to query by geography

```sql
-- Find Edina-area people needing enrichment
SELECT * FROM people.people 
WHERE 'geo:edina_25mi' = ANY(tags)
  AND msv_date IS NULL;

-- Find enriched people ready to invite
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
- Adding a geo tag for a new city requires **zero schema changes**.

## LEAD AGENT HANDOFF

The Oliabo Edina agent trained the fleet and onboarded the Lead agent. After 48 hours of training support, Edina focuses exclusively on its own pipeline.

### Handoff checklist (Edina → Lead)
- [ ] All scout configs on Foxtrot4 documented (config/{city}.json)
- [ ] Training docs in each scout's workspace
- [ ] FEC loader script in Lead's profile (scripts/fec-loader.py)
- [ ] Check-in cron transferred to Lead's profile
- [ ] Agent manual synced to shared location
- [ ] Lead knows the chain: Brian → Lead → Scouts
- [ ] Lead assists Followup agent with reply handling

After handoff, Edina only touches `pipeline = 'oliabo_edina'` and `'geo:edina_25mi'` queries.

## SOURCE SPREADING RULE

**MAX 3 per source group per week.** Never crush one source.

When picking the top 250 for a send cycle, spread across source groups so 14 people from the same church don't all get the same email in one week.

```sql
-- Tag source_group on tasks, then limit per group
SELECT t.* FROM people.tasks t
JOIN people.people p ON p.id = t.person_id
WHERE t.status = 'pending' AND t.task_type = 'send_invite'
ORDER BY (
  SELECT COUNT(*) FROM people.tasks t2
  WHERE t2.source_group = t.source_group AND t2.status = 'completed'
) ASC, t.priority DESC
LIMIT 250;
```

## AGENT FLEET COMMAND CHAIN

```
Brian
  └── Oliabo Lead (fleet commander)
        ├── Edina Scout (local events — Edina only)
        ├── Chicago Scout
        ├── Nashville Scout
        ├── Atlanta Scout
        ├── Dr. Jerry Zoom Scout (weekly Tuesday Zoom)
        ├── Followup Agent (open/reply/click engagement)
        └── Influencer Scout (influencer discovery, 30-min scan cycle)
```

All agents use the same database, same 15 tables, same rules. No exceptions.

## PITFALLS (lessons learned the hard way)

### ❌ Don't assume `people.people` queries with LIKE patterns will be fast (200M+ rows)
The `people.people` table has ~201M rows as of Jul 2026. The `source` column is indexed for **exact match** — queries using `source = 'npi_atlanta'` return instantly, but `source LIKE 'npi_atlanta%'` or `source LIKE 'npi_%'` trigger full table scans and time out. Always use exact source match.

### ❌ `created_date` has no default — NULL after INSERT (Jul 13, 2026)
The `people.people.created_date` column has **no `DEFAULT NOW()`** in the schema. Any INSERT that does NOT explicitly set it leaves it NULL. This means:
- You **cannot** filter by creation date to find recently-inserted records
- The backfill query pattern (`WHERE p.created_date >= NOW() - INTERVAL '1 hour'`) returns 0 rows

**If you need to identify newly-inserted records, either:**
1. Set `created_date = NOW()` in your INSERT values explicitly
2. Or use a different filter — e.g., select people with your source value who DON'T yet have pipeline entries (the `NOT EXISTS` pattern with `pipelines`)

**Check if a column has a default before writing INSERT scripts:**
```sql
SELECT column_name, column_default 
FROM information_schema.columns 
WHERE table_schema='people' AND table_name='people' AND column_name='created_date';
-- If column_default IS NULL → you must set it in your INSERT or lose the age signal
```

**Indexes that DO work fast:**
- `id` (PK) — point lookups
- `lower(primary_email)` — fast email lookups
- `tags` (GIN) — array containment queries

**Queries that WILL time out:**
```sql
-- BAD: full table scan on 200M rows
SELECT COUNT(*) FROM people.people WHERE state = 'GA';
-- BAD: JOIN with GROUP BY without index on the join column
SELECT p.source, COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta' GROUP BY p.source;
```

**Workarounds:**
- Use `pg_class.reltuples` for estimates: `SELECT reltuples::bigint FROM pg_class WHERE relname='people';`
- Use indexed columns in WHERE clauses (source, state, id, primary_email)
- Avoid JOINs between people.people and other tables unless filtering by an indexed column first
- Use temp tables for multi-step dedup patterns

### ❌ Don't rely on `ON CONFLICT DO NOTHING` for dedup on `people.people`
The only unique constraint on `people.people` is `id` (PK, auto-increment). `ON CONFLICT DO NOTHING` will NOT prevent duplicates because each insert gets a new auto-incrementing id. To deduplicate:
```python
# Pre-check approach (indexed column = fast)
cur.execute("SELECT lower(primary_email) FROM people.people WHERE primary_email IN %s",
            (tuple(emails),))
existing = set(row[0] for row in cur.fetchall())
new_leads = [ld for ld in all_leads if ld.email.lower() not in existing]
```
Or use `RETURNING id` and match by email afterward.

### ❌ Don't SELECT after INSERT — use RETURNING id
After inserting into people.people, don't try to find the new row with a SELECT (it'll time out on the 200M+ table). Use PostgreSQL's `RETURNING id` clause:
```python
psycopg2.extras.execute_values(cur,
    "INSERT INTO people.people (...) VALUES %s RETURNING id",
    rows, template=..., page_size=200)
inserted_ids = [row[0] for row in cur.fetchall()]
```
Then use the returned IDs to create pipeline entries, email records, etc.

### ❌ ⚠️ execute_values + page_size + RETURNING id = LOST IDS (Jul 13, 2026)
**Critical pitfall:** When using `psycopg2.extras.execute_values` with a `page_size` that is **smaller than your batch**, the function splits the batch into sub-batches (one per `page_size` rows). `RETURNING id` fires per sub-batch, but **`cur.fetchall()` only returns the IDs from the LAST sub-batch**, not the entire batch.

**What happens:** 500-row batch, `page_size=200` → 3 sub-batches (200+200+100). `fetchall()` returns only the last 100 IDs. The other 400 rows ARE inserted but their IDs are lost — you cannot create pipeline entries, email records, or tasks for them.

**❌ Broken pattern (loses ~80% of IDs):**
```python
for i in range(0, len(rows), 500):
    batch = rows[i:i+500]
    psycopg2.extras.execute_values(cur,
        "INSERT INTO people.people (...) VALUES %s RETURNING id",
        batch, template=..., page_size=200)  # page_size < batch = LOST IDS
    inserted_ids = [row[0] for row in cur.fetchall()]  # Only last sub-batch!
```

**✅ Fix 1 — page_size == batch size (one sub-batch = all IDs returned):**
```python
for i in range(0, len(rows), 500):
    batch = rows[i:i+500]
    psycopg2.extras.execute_values(cur,
        "INSERT INTO people.people (...) VALUES %s RETURNING id",
        batch, template=..., page_size=500)  # page_size == batch size
    inserted_ids = [row[0] for row in cur.fetchall()]  # All IDs returned
```

**✅ Fix 2 — Don't rely on RETURNING id at all. Backfill pipeline entries later:**
```python
# 1. Insert everything (no RETURNING id)
psycopg2.extras.execute_values(cur,
    "INSERT INTO people.people (...) VALUES %s ON CONFLICT DO NOTHING",
    rows, template=..., page_size=500)
conn.commit()

# 2. Backfill pipeline entries for the new source
cur.execute("""
    INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
    SELECT p.id, 'oliabo_chicago', 'suspect', 'Chicago', 'IL', 55
    FROM people.people p
    WHERE p.source = 'npi_chicago'
      AND p.created_date >= NOW() - INTERVAL '1 hour'
      AND NOT EXISTS (
          SELECT 1 FROM people.pipelines pl
          WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_chicago'
      )
""")
```
Fix 2 is more reliable for large batches because it doesn't depend on cursor state. The backfill query is fast because `source` is indexed.
I created `edina_25mi BOOLEAN` — Brian corrected me. Geography goes in `tags TEXT[]` with a `geo:` prefix. One column handles every city forever. Zero schema changes.

### ❌ Don't confuse geography with processing status
`geo:edina_25mi` means "they live near Edina" — permanent. `msv_date` / `msv_result` means "MSV has processed them" — updates as work progresses. These are different concerns, different columns. Never remove geography tags.

### ❌ Don't try template bulk emails
Brian rejected template-based invitations. Each email must be individually researched (holehe, maigret, MSV, SearXNG) and handcrafted with a personal opening. 1 minute per email, 250 emails, ~4 hours.

### ❌ Don't trust raw DB scores — adjust dynamically during research
When researching a person for an email, dynamically adjust their score based on what you find:
- Health/wellness professional → +15
- MLM background → +20
- Social profiles found → +5 each
- Interests listed → +5
- Mentioned online → +2-3
- Educator → +5
Update the score in the database immediately so all agents see the same adjusted value.

### ❌ Don't give 90+ lightly
90-99 is for **hitters only** — CEO, founder, billionaire, 100K-person downlines, 30+ years MLM. People who'd be on stage, not in the audience.
- 80-89: Strong prospect (health pro, experienced distributor)
- 70-79: Good prospect
- 60-69: Solid
- 50-59: Average
- 40-49: Low priority
To break 90, need at least 2 elite signals (C-suite title, MLM depth, wealth indicators). Without them, cap at 89.

### ❌ Don't send before holehe validates
Every email must pass holehe before being sent. Only `holehe_status = 'valid'` emails enter the send queue. If holehe finds nothing — skip, move to next prospect.

### ❌ Don't write `source` column to pipelines — it doesn't exist
`people.pipelines` has NO `source` column. Many scripts try `INSERT INTO people.pipelines (person_id, pipeline, status, source, ...)`. This throws `column "source" does not exist`. The correct insert is:
```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
VALUES (123, 'oliabo_atlanta', 'suspect', 'Atlanta', 'GA', 60)
ON CONFLICT DO NOTHING;
```
The source identifier lives on `people.people.source`, not on the pipeline entry. Join on `person_id` to get the source.

### ❌ Don't use invalid pipeline status values
`pipelines.status` has a check constraint allowing only: `suspect, prospect, customer, downline, upline, crossline, closed_won, closed_lost, dormant, never_approached`. Any other value (e.g. `'new'`, `'pending'`) will throw a check constraint violation. Use the `people.people.status` column for custom processing flags instead.
Check `email_tracking` before sending. The query pattern:
```sql
WHERE NOT EXISTS (
  SELECT 1 FROM people.email_tracking et 
  WHERE et.person_id = p.id AND et.event_type = 'sent'
)
```

### ❌ Don't crush one source in one week
14 people from the same church all get the same email → awkward. MAX 3 per source group per week. Spread across the whole pool.

### ❌ Don't send to people who said no
Pipeline status `closed_lost` or `dormant` means don't contact. Check before sending.

### ❌ Don't try to run Hermes headless via nohup/setsid
Hermes requires a TTY. Use `screen -dmS` sessions instead — they create a proper pseudo-terminal. Pattern:
```bash
screen -dmS session_name bash -c "cd /home/user && hermes -p profile_name"
```

### ❌ Don't use Redis. Don't create new tables. Don't queue work.
Flags in the database replace all of these. Status column → claim → process → complete. That's the whole system.

## REFERENCE FILES

- `references/agent-manual.md` — Full workflow details, SQL reference, all column definitions
- `references/migration-guide.md` — Cross-DB migration techniques (Python batch scripts, name matching, email fallback, A2A agent registration)
- `references/campaign-sql-quickref.md` — Campaign-specific SQL patterns (prospect counts, task creation, pipeline queries, open tracking)
- `references/campaign-quickref.md` — June/July 2026 campaign calendar, task queue counts, email template framing
- `references/fec-bulk-import.md` — FEC donor import method (Python + psql COPY, all states, all election cycles)
- `references/anythingllm-architecture.md` — Agent fleet architecture document uploaded to AnythingLLM K11-Alpha Workspace
- `references/influencer-scan-pattern.md` — Influencer discovery via SearXNG + existing DB keyword search, 30-minute automation cycle
- `references/scout-reporting-cadence.md` — Scout-to-Lead reporting every 45 min, Lead-Followup sync every 2 hours, cron setup
- `references/followup-reply-guide.md` — Reply handling flow for the Followup Agent
- `references/postgresql-patterns.md` — Cross-DB queries, COPY vs \\\\copy, temp table scope, JSONB construction, UUID joins, ON CONFLICT behavior, permission fixes
- `references/cron-mode-pg-connection.md` — Dual-database connection patterns, PGPASSFILE vs PGPASSWORD, timeout handling for cron cycles
- `references/handcrafted-email-send.md` — Deep research + personal writing method for 250/day sends
- `references/agent-launch-procedure.md` — Screen session launch, A2A registration, troubleshooting
- `references/holehe-validation-workflow.md` — Pre-send email validation, continuous validator, fallback chain, schedule
- `references/npi-pipeline-linking.md` — Batch pipeline INSERT pattern for NPI leads after discovery (pipelines has no `source` column, use NOT LIKE exclusion + NOT EXISTS)
- `references/chicago-bulk-pipeline-linking.md` — Proven INSERT-SELECT-LIMIT loop for linking 23K+ providers to a pipeline in ~15s
- `references/people-unified-query-patterns.md` — Range-scan query patterns for the 200M+ row people table (source LIKE alternatives)
