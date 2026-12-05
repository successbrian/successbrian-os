---
name: crm-email-tracking
description: "Normalized CRM schema (people→emails→events), open/click tracking via Tailscale Funnel, engagement-based quality scoring, email quality management, send scheduling."
version: 3.4.0
author: Oliabo Edina Agent / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [crm, email-tracking, open-tracking, quality-scoring, people-schema, events, analytics, email-quality, send-scheduling]
---

# CRM & Email Tracking System

## 🔴 SCHEMA MIGRATION NOTICE (June 12, 2026)

As of June 12, ALL people data has been migrated from `ecosystem_central.lead_scraper.*` to `people_unified.people.*`.

- `lead_scraper.email_events` → `people.email_tracking`
- `lead_scraper.emails` → `people.emails`
- `lead_scraper.oliabo_leads` → `people.people`

**The tracking URL format, tracker server, followup protocol, and reply handling documented below are still current.** Only the storage moved. For the current schema and connection info, load the `people-unified` skill.

## Two Email Systems

There are TWO email tables in the ecosystem. The normalized schema (`people→emails→email_events`) was the original design. The `lead_emails` table is the one actually in use (June 10, 2026+).

### 🔴 CRITICAL LESSON (June 12, 2026): ALWAYS Check Both Email Tables

There are TWO email tables. They have different data and different populations:

| Table | Records | Source | Population |
|-------|---------|--------|------------|
| `lead_scraper.lead_emails` | ~571 | Old scout cycles (idea_cycle, chicago_scout) | Mostly Chicago/Atlanta/Nashville |
| `lead_scraper.emails` | ~973K | MSV enrichment of leads | 767K+ linked to MN leads via UUID join |

**The mistake:** Reported "28 Edina emails available" by only checking `lead_emails`. The `emails` table had 326 Edina-area unsent. Always check BOTH tables.

**JOIN PATTERN for `emails` table — use UUID, NOT ::text cast:**
```sql
-- ✅ FAST — uses indexes on person_id and person_uuid
SELECT l.id, l.full_name, e.email
FROM lead_scraper.oliabo_leads l
JOIN lead_scraper.emails e ON e.person_id = l.person_uuid
WHERE l.location_city ILIKE 'edina%';

-- ❌ SLOW — ::text cast prevents index use, times out on 973K × 1.18M
SELECT ... ON e.person_id::text = l.person_uuid::text  -- BAD
```

**Why `emails` has data but `lead_emails` doesn't for new leads:**
- Frazer CMS / NPI / church names go into `oliabo_leads` (names only)
- MSV enrichment → creates entries in `lead_scraper.people` + `lead_scraper.emails`
- MSV does NOT populate `lead_scraper.lead_emails`

### lead_emails — Actively In Use

Table: `lead_scraper.lead_emails`
Linked to: `lead_scraper.oliabo_leads(id)` via `lead_id`

One row per email address per lead. Each email has independent quality scoring and delivery status.

| Column | Type | Purpose |
|--------|------|---------|
| `id` | SERIAL PK | Auto |
| `lead_id` | INTEGER | FK to oliabo_leads(id) |
| `email` | TEXT | The address |
| `email_type` | TEXT | 'primary', 'alt' |
| `quality_score` | INTEGER | Independent per-email (default 50) |
| `quality_reason` | TEXT | Why score is what it is |
| `open_count` | INTEGER | Incremented on pixel load |
| `last_opened_at` | TIMESTAMPTZ | Last open |
| `reply_count` | INTEGER | Incremented on human reply |
| `last_replied_at` | TIMESTAMPTZ | |
| `click_count` | INTEGER | Link clicks |
| `last_clicked_at` | TIMESTAMPTZ | |
| `bounce_count` | INTEGER | Delivery failures |
| `last_bounced_at` | TIMESTAMPTZ | |
| `bounce_reason` | TEXT | Why it bounced |
| `is_bouncing` | BOOLEAN | TRUE = don't send to this address |
| `inbox_full` | BOOLEAN | TRUE = undeliverable |
| `unsubscribed` | BOOLEAN | TRUE = opted out |
| `unsubscribed_at` | TIMESTAMPTZ | |
| `verified` | BOOLEAN | Confirmed working |
| `verified_at` | TIMESTAMPTZ | |
| `verification_source` | TEXT | How it was verified |
| `source` | TEXT | Where the email came from |
| `send_order` | INTEGER | 1 = best, 2 = second try, etc. |
| `planned_send_date` | DATE | Which event this email is scheduled for |
| `target_event` | TEXT | e.g. "June 11", "June 25" |
| `last_sent_at` | TIMESTAMPTZ | When it was last sent to |
| `send_count` | INTEGER | How many times sent |
| `created_at` / `updated_at` | TIMESTAMPTZ | Auto |

**Constraints:** `UNIQUE(lead_id, email)` — prevents duplicate rows per lead.

#### Creating the lead_emails table

```sql
CREATE TABLE IF NOT EXISTS lead_scraper.lead_emails (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER,
    email TEXT NOT NULL,
    email_type TEXT DEFAULT 'unknown',
    quality_score INTEGER DEFAULT 50,
    quality_reason TEXT,
    open_count INTEGER DEFAULT 0,
    last_opened_at TIMESTAMP WITH TIME ZONE,
    reply_count INTEGER DEFAULT 0,
    last_replied_at TIMESTAMP WITH TIME ZONE,
    click_count INTEGER DEFAULT 0,
    last_clicked_at TIMESTAMP WITH TIME ZONE,
    bounce_count INTEGER DEFAULT 0,
    last_bounced_at TIMESTAMP WITH TIME ZONE,
    bounce_reason TEXT,
    is_bouncing BOOLEAN DEFAULT FALSE,
    inbox_full BOOLEAN DEFAULT FALSE,
    unsubscribed BOOLEAN DEFAULT FALSE,
    unsubscribed_at TIMESTAMP WITH TIME ZONE,
    verified BOOLEAN DEFAULT FALSE,
    verified_at TIMESTAMP WITH TIME ZONE,
    verification_source TEXT,
    source TEXT,
    send_order INTEGER DEFAULT 1,
    planned_send_date DATE,
    target_event TEXT,
    last_sent_at TIMESTAMP WITH TIME ZONE,
    send_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(lead_id, email)
);
```

The FK constraint is intentionally omitted because `successbrian` does not own `oliabo_leads` (owned by `postgres`). Keep the reference as an unenforced integer.

### emails + people — Normalized Schema (Built June 10, 2026)

Tables: `lead_scraper.people`, `lead_scraper.emails`, `lead_scraper.email_events`
Linked via UUID foreign keys.

Built for Brian's vision: one UUID per unique person, multiple emails per person, independent open/bounce tracking per email address. The lead_emails table remains the active sending table as of June 10.

```sql
CREATE TABLE lead_scraper.people (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    full_name TEXT NOT NULL, city TEXT DEFAULT '',
    quality_score INTEGER DEFAULT 30, status TEXT DEFAULT 'new',
    source TEXT DEFAULT '', created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE lead_scraper.emails (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    person_id UUID NOT NULL REFERENCES lead_scraper.people(id) ON DELETE CASCADE,
    email TEXT NOT NULL, email_type TEXT DEFAULT 'primary',
    open_count INTEGER DEFAULT 0, last_opened_at TIMESTAMPTZ,
    bounce_count INTEGER DEFAULT 0, quality_boost INTEGER DEFAULT 0,
    verified BOOLEAN DEFAULT FALSE, created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(person_id, email)
);
CREATE TABLE lead_scraper.email_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email_id UUID NOT NULL REFERENCES lead_scraper.emails(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL, event_data JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Why UUID:** Cross-system portability — UUIDs don't need sequence coordination between Foxtrot4, Gamma, and Alpha processing machines.

### email_events — Tracking Events

Table: `lead_scraper.email_events`

| Column | Type | Purpose |
|--------|------|---------|
| `id` | UUID PK | Auto |
| `email_id` | UUID FK→emails | Which email |
| `event_type` | TEXT | 'sent', 'opened', 'clicked', 'bounced', 'replied' |
| `event_data` | JSONB | IP, user-agent, destination URL |
| `created_at` | TIMESTAMPTZ | When it happened |

## 🔴 CRITICAL RULE: Never Email Deceased People

**NEVER send email to a person marked as deceased.** Deceased records have `status='deceased'` or `source LIKE '%obituary_deceased%'` or notes containing "deceased". These must be filtered at every stage:

### Enforcement Points

1. **Ingest** (`email-quality-manager.py`): The SQL filter includes:
   ```sql
   AND (l.status IS DISTINCT FROM 'deceased')
   AND (l.source NOT LIKE '%obituary_deceased%')
   AND (l.notes IS NULL OR l.notes NOT ILIKE '%deceased%')
   ```

2. **Scheduler** (`email-send-scheduler.py`): The WHERE clause for scheduling includes the same three checks.

3. **City Tagger** (`city-tagger.py`): The UPDATE queries exclude deceased records from region/country tagging.

4. **Cleanup**: Periodically purge deceased emails from `lead_emails`:
   ```sql
   DELETE FROM lead_scraper.lead_emails e
   USING lead_scraper.oliabo_leads l
   WHERE e.lead_id = l.id
     AND (l.status = 'deceased' OR l.source LIKE '%obituary_deceased%');
   ```

### Why Deceased Emails Slipped Through (June 10, 2026)

Celebrity obituary records (Anthony Head, Stacey King, James Handy) had `city='minnesota'` and were tagged as `edina_50mi` by the city tagger (generic "minnesota" matched the MN rule). Their primary emails went to June 11 batch and secondary emails to June 25. All three were caught and removed.

**Lesson:** Generic state-level cities ("minnesota") from obituary sources are suspicious. Obituary_deceased entries with non-specific cities should never be scheduled — they're likely celebrity deaths, not local people.

## 🔴 CRITICAL RULE: The Teresia Lathe Rule (Stagger Multi-Email Sending)

**NEVER send to more than one email address for the same person on the same day.**

If a lead has multiple emails (e.g. `rayfield_amber@hotmail.com` and `richard.rayfield@yahoo.com`):
1. Pick the BEST email (highest quality_score → most social signals → most active)
2. Send to that ONE email for the current event
3. Wait 2 weeks (next event) before trying the next email
4. NEVER blast all emails at once — the person will feel harassed and unsubscribe from everything
5. After sending to email 1, wait for a reply. If they reply, you have the right channel — don't send to email 2 at all. Only use email 2 if email 1 bounces or gets no response.

### How The Scheduler Handles This

The `email-send-scheduler.py` script:
1. Orders emails per lead by `quality_score DESC`
2. Sets `send_order=1` for best email, `send_order=2` for next, etc.
3. Maps `send_order` to biweekly events: 1→next event, 2→2 weeks later, 3→4 weeks later
4. Stores the planned date in `planned_send_date` and event name in `target_event`

**Multi-Email Example (from production, June 10):**
```
Jill Crandall (Edina)
  spcO20@hotmail.com  → June 11  (order 1, highest quality)
  jdjO13@hotmail.com  → June 25  (order 2, 2 weeks later)

Aaron Anderson (Hopkins)
  aranderson227@gmail.com → June 11  (order 1)
  dbugsmiles@aol.com     → June 25  (order 2)
```

## 🔴 CRITICAL RULE: Block Role Emails

**NEVER store role-based or generic email addresses.** These are organizational accounts, not personal:

```
info@, sales@, orders@, support@, admin@, hello@, contact@,
team@, jobs@, hr@, careers@, help@, noreply@, no-reply@,
newsletter@, press@, media@, marketing@, billing@, accounts@,
feedback@, privacy@, legal@, abuse@, postmaster@, webmaster@,
office@, manager@, director@, booking@, reservations@,
enquiry@, inquiries@, customer@, service@, editor@,
recruitment@, talent@, partnerships@, vendors@
```

### Enforcement

The `email-quality-manager.py` ingest function has a SQL-level filter that skips any email matching the blocklist pattern:
```sql
AND NOT (l.email ~* '^(info|sales|orders|support|admin|hello|contact|team|jobs|hr|careers|help|noreply|
  no-reply|newsletter|press|media|marketing|billing|accounts|feedback|privacy|legal|abuse|postmaster|
  webmaster|office|manager|director|booking|reservations|enquiry|inquiries|customer|service|editor|
  recruitment|talent|partnerships|vendors)@')
```

This runs at ingest time. Role emails already in the database should be purged via:
```sql
DELETE FROM lead_scraper.lead_emails WHERE email ~* '^(info|sales|orders|...)@';
UPDATE lead_scraper.oliabo_leads SET email = NULL WHERE email ~* '^(info|sales|orders|...)@';
```

## Email Quality & Duplicate Management

### Duplicate Detection

The `email-quality-checker.py` script finds four types of quality issues:

1. **Same email across different leads** — One email address linked to multiple lead IDs. Flagged as SUSPICIOUS if cities differ (shared/generic email), REVIEW if same city (duplicate entry likely).
2. **Role/generic emails** — info@, contact@, etc. Blocked at ingest.
3. **Low quality scores** — quality_score < 20. Review for removal.
4. **Suspicious domains** — Temporary email domains (guerrillamail, mailinator), file extensions (.png, .jpg scraping artifacts).

Run:
```bash
python3 /home/successbrian/.hermes/scripts/email-quality-checker.py
```

### Marking Bad Emails

```bash
python3 email-quality-checker.py mark <email>     # Sets quality_score=0 with reason
python3 email-quality-checker.py merge <keep_id> <merge_id>  # Merge duplicate leads
```

### Duplicate Dedup Pattern (when same email appears across rows)

When the same email addresses appear in `oliabo_leads` from different discovery cycles:

```sql
-- Keep the earliest discovered copy, mark rest as pending for enricher
WITH dupes AS (
  SELECT id, email,
    ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) as rn
  FROM lead_scraper.oliabo_leads
  WHERE email IS NOT NULL AND email != ''
    AND (status = 'new' OR status = 'pending')
)
UPDATE lead_scraper.oliabo_leads o
SET status = 'pending',
    notes = COALESCE(notes, '') || ' | Duplicate — set to pending for Meghan enricher'
FROM dupes d
WHERE o.id = d.id AND d.rn > 1;
```

## Email Send Scheduling

### Biweekly Event Schedule

Oliabo Opportunity Nights run every 2 weeks on Thursdays, 6:30-8pm. The scheduler maps `send_order` to events:

| Event | Date | Scheduled For |
|-------|------|--------------|
| June 11 | 6/11 | Primary emails (send_order=1) |
| June 25 | 6/25 | Second emails (send_order=2) + new leads |
| July 9 | 7/9 | Third emails + new leads |
| (continues) | | |

### Scheduling Commands

```bash
python3 /home/successbrian/.hermes/scripts/email-send-scheduler.py
  # Assigns send_order by quality, plans send dates per event

python3 email-send-scheduler.py next [N]
  # Shows next N emails to send today

python3 email-send-scheduler.py report
  # Overview of scheduled sends per event
```

### After Sending

```python
# Mark the email as sent
UPDATE lead_scraper.lead_emails 
SET last_sent_at = NOW(), send_count = send_count + 1 
WHERE id = <email_id>;
```

## Email Tracking — Public-Facing Server on Node Zero (Updated June 11, 2026)

The email tracker runs as a **systemd service** on **node zero** (srv1485029, `successbrianvps.com`), accessible from the public internet. Email clients fetch tracking pixels from this public URL — no Tailscale dependency.

### Tracker URL Format (CURRENT)

The canonical format uses a **city path + token** pattern for clean campaign tracking:

```html
<img src="http://successbrianvps.com:7777/edina?open=0624423"
     width="1" height="1" alt=""/>
```

**URL structure:** `http://successbrianvps.com:7777/{city}?open={MMDD}{email_id}`

| Part | Meaning | Example |
|------|---------|---------|
| `{city}` | Lowercase city name | `edina`, `chicago`, `nashville`, `atlanta` |
| `{MMDD}` | Event date (2-digit month + day) | `0624` = June 24, `0715` = July 15 |
| `{email_id}` | Primary key from `lead_emails` table | `423` |

**Why this format:**
- **By campaign:** The URL path has the city — query `event_data->>'city'` to group opens by campaign
- **By meeting date:** The first 4 chars of `open` token encode the event date — query `LEFT(event_data->>'token', 4)` to group by event
- **No raw emails in URLs** — uses integer DB id instead
- **Short and readable** — no verbose query params

### URL Format Support (Legacy)

The tracker also handles two legacy formats for backward compatibility:

1. **Old query string:** `/track/open?email=person@domain.com&event=2026-06-24`
2. **UUID path:** `/track/open/<email_uuid>`

### Systemd Service Setup (Node Zero)

```bash
# Upload tracker
scp email-tracker.py ubuntu@100.118.196.66:~/email-tracker.py

# Install service
ssh ubuntu@100.118.196.66 "
sudo tee /etc/systemd/system/email-tracker.service << 'EOF'
[Unit]
Description=Oliabo Email Open/Click Tracker
After=network.target

[Service]
Type=simple
User=ubuntu
ExecStart=/usr/bin/python3 /home/ubuntu/email-tracker.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload && sudo systemctl enable email-tracker && sudo systemctl start email-tracker
sudo ufw allow 7070/tcp"

# Verify
curl -s http://successbrianvps.com:7777/health
# → {"status": "tracker_online"}
```

### Tracker Code (key fragment — URL parsing)

```python
VALID_CITIES = {'edina', 'chicago', 'nashville', 'atlanta'}

class TrackerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path_parts = parsed.path.strip('/').split('/')
        qs = parse_qs(parsed.query)
        city = path_parts[0] if path_parts else ''

        # New format: /{city}?open={MMDD}{email_id}
        if city in VALID_CITIES and 'open' in qs:
            token = qs['open'][0]
            email_id = token[4:]  # Skip MMDD prefix
            if email_id.isdigit():
                log_event(int(email_id), 'opened', {
                    'ip': self.client_address[0],
                    'city': city,
                    'token': token,
                })
                # Return 1x1 transparent GIF
                ...
```

### Generating the Tracking URL in Send Scripts

```python
# In send_email(to_email, to_name, email_id):
mmdd = EVENT_DATE.replace('-', '')[2:6]  # '2026-06-24' → '0624'
tracker_url = f"http://successbrianvps.com:7777/{CITY}?open={mmdd}{email_id}"
```

Where `CITY` is a module-level constant (e.g., `"edina"`, `"chicago"`) and `email_id` is the `lead_emails.id` integer fetched before sending.

### Checking Opens by Campaign and Event

```sql
-- Total opens
SELECT COUNT(*) FROM lead_scraper.email_events WHERE event_type = 'opened';

-- Opens by campaign (city)
SELECT event_data->>'city' as campaign, COUNT(*)
FROM lead_scraper.email_events WHERE event_type = 'opened'
GROUP BY campaign ORDER BY COUNT(*) DESC;

-- Opens by event date
SELECT LEFT(event_data->>'token', 4) as event_mmdd, COUNT(*)
FROM lead_scraper.email_events WHERE event_type = 'opened'
GROUP BY event_mmdd ORDER BY event_mmdd;

-- Recent opens with details
SELECT created_at, event_data FROM lead_scraper.email_events
WHERE event_type = 'opened'
ORDER BY created_at DESC LIMIT 20;

-- Opens by campaign + event date combo
SELECT event_data->>'city' as campaign,
       LEFT(event_data->>'token', 4) as event_mmdd,
       COUNT(*)
FROM lead_scraper.email_events WHERE event_type = 'opened'
GROUP BY campaign, event_mmdd ORDER BY campaign, event_mmdd;
```

### Event Followup / Open Retargeting

The day after each event, run the followup engine:

```bash
python3 /home/successbrian/pipeline/event-followup.py \
  --event 2026-06-24 --city edina \
  --gmail oliabo.edina@gmail.com --password "app-password"
```

This queries all tracking pixels opened for that event's MMDD and sends a personalized followup to every opener:

**Email tone:** Warm, conversational, personal. Signed as **"Meghan, Brian Lathe's AI Assistant"**.

```
Subject: Thanks for your interest — did you make it?

Hi {first_name},

I noticed you took a look at the invite for our Oliabo
Opportunity Night this week — thank you for that!

I wanted to follow up personally and ask:
  • Did you get a chance to attend?
  • If so, did you try the Oliabo Extra Virgin Olive Oil?
  • Do you have any questions about what we're building?

Just hit reply — I read every response personally.

Best,
Meghan
Brian Lathe's AI Assistant
```

The followup script lives at `/home/successbrian/pipeline/event-followup.py` and is also deployed to Foxtrot4's scheduler.

### 🔴 Pitfall: June 11 Tracking Was Broken (POSTMORTEM)

The 298 June 11 emails had tracking pixels pointing to `https://k11-alpha.tail957751.ts.net:8443/` — wrong machine AND wrong port. **Zero opens recorded** despite sends completing.

**Root cause:** Two bugs:
1. **Wrong port** — Emails used port 8443 (Tailscale HTTPS), tracker ran on port 8089
2. **Wrong URL format** — Emails passed email as `?email=x`, tracker expected `/track/open/<uuid>`

**Fix applied June 11:**
- Tracker moved from k11-alpha → node zero (`successbrianvps.com`)
- Port changed from 8089 → 7070
- URL format changed to `/city?open={MMDD}{email_id}`
- Systemd service created (auto-restart, survives reboots)
- All send scripts updated with new URL format
- No way to retroactively fix the 298 already-sent emails

**Lesson:** Test tracking pixel BEFORE batch send. Verify with `curl -o /dev/null -w '%{http_code}' http://successbrianvps.com:7777/health`.

### ⚠️ Note: HTTP is fine for tracking pixels

Email clients load tracking pixels over HTTP without issues. HTTPS is not required for 1x1 image embeds.

## Reply Detection

Every 30 min, inbox check scans for human replies and adds **+10** to quality_score.

## Quality Scoring Per Email

| Event | Quality Change |
|-------|---------------|
| Email sent | 0 |
| Email opened | **+5** (capped at 100) |
| Link clicked | **+3** |
| Human replied | **+10** |
| Email bounced | **-20** (and sets `is_bouncing=TRUE`) |
| Inbox full detected | Score → 0 |
| Unsubscribed | Score → 0 |

## Email Quality Manager

```bash
python3 /home/successbrian/.hermes/scripts/email-quality-manager.py
  # Ingest new emails + report

python3 email-quality-manager.py ingest    # Pull new emails from oliabo_leads
python3 email-quality-manager.py report    # Show email health
python3 email-quality-manager.py bounce <lead_id> <email> "reason"
python3 email-quality-manager.py inbox_full <lead_id> <email>
```

## 🔴 CRITICAL RULE: The Shared Email Rule — Never Merge Without Verification

When the same email address is linked to multiple leads (e.g. a family sharing `snoopy88@hotmail.com`), **do NOT auto-merge them.** The email might belong to one specific person, not everyone it's linked to.

### How to Resolve

Use the `email-shared-resolver.py` script, which runs holehe + Instagram API to identify the real owner:

1. Run `holehe` on the shared email → discovers which social platforms it's registered on
2. Try Instagram API (email local part as username guess) → gets `full_name` and `bio`  
3. If the Instagram `full_name` matches one of the leads → keep the email on that lead, **unlink it from the others**
4. If no social match → leave the email on ALL leads (can't determine who's right)

```bash
python3 /home/successbrian/.hermes/scripts/email-shared-resolver.py
```

### The Resolver's Decision Matrix

| Social Found | Name Matches Lead | Action |
|-------------|-------------------|--------|
| Instagram profile | Yes, one specific lead | Keep email on that lead, unlink from others |
| Instagram profile | Yes, multiple leads (same family) | Keep email on all — it IS a shared family email |
| Instagram profile | No match at all | Leave on all leads — can't determine who's right |
| No social found | N/A | Leave on all leads — no verification available |
| Role email (info@) | N/A | Delete from ALL leads — not a person |

### What NOT To Do

- **Never delete all copies of a shared email** — one of them IS the right person
- **Never merge different people** into one lead just because they share an email
- **Never assume same email = same person** — families, roommates, and coworkers share emails
- **Do not waste time on role emails** — just delete them (info@, sales@, etc.)

## 🔴 CRITICAL RULE: SQL Quoting — NEVER Use json.dumps() in INSERT VALUES

**json.dumps() produces double-quoted strings that PostgreSQL interprets as column identifiers**, not string literals. This caused an entire batch of 200+ names to fail silently when the INSERT appeared to run but actually errored:

```python
# BAD — json.dumps wraps in double quotes → PG reads "Stella Volkov" as column reference
sql = f"INSERT INTO leads (name) VALUES ({json.dumps('Stella Volkov')});"
# ERROR:  column "Stella Volkov" does not exist

# GOOD — escape single quotes manually
safe_name = name.replace("'", "''")
sql = f"INSERT INTO leads (name) VALUES ('{safe_name}');"
# INSERT 0 1
```

### The pattern to use for all INSERT statements:

```python
def safe(val):
    """Escape a string value for SQL INSERT."""
    if val is None:
        return 'NULL'
    return "'" + str(val).replace("'", "''") + "'"

# Usage:
sql = f"INSERT INTO leads (name, email) VALUES ({safe(name)}, {safe(email)});"
```

### Where this bites you:
- Bulk INSERT loops (200+ names silently fail)
- Any `ON CONFLICT DO NOTHING` — the error is swallowed, you see `INSERT 0 0` instead of the actual error
- Cross-database patterns where you query DB A then INSERT into DB B

### Detection:
After any batch INSERT, check for actual success:
```sql
SELECT COUNT(*) FROM target_table WHERE discovered_at > now() - interval '5 minutes';
```
If count is 0 but you expected N, you have a quoting issue.

## Pipeline Lifecycle: The Three Statuses

Brian and Meghan defined this lifecycle for the enrichment pipeline, June 10 2026:

| Status | Meaning | Who Acts |
|--------|---------|----------|
| `pending_export` | Found a name, needs enrichment (email/phone lookup) | Meghan's system pulls these |
| `exported` | Sent to processing machine (Foxtrot4/Gamma/Alpha) | Automation flips this |
| `ready_to_send` | Enriched with email/phone, cleared for human outreach | This agent sends |

### How to use:

```sql
-- When you find a name without an email:
UPDATE leads SET status = 'pending_export' WHERE id = N;

-- When you ship names to Meghan's pipeline:
UPDATE leads SET status = 'exported' WHERE id IN (N, M, O);

-- When enriched data comes back with an email:
UPDATE leads SET status = 'ready_to_send', email = 'person@example.com' WHERE id = N;
```

**NEVER schedule a send to a lead whose `full_name` is not a real person's name.** Scraping tools often save page titles, article headlines, or business names as the "full_name" instead of the actual person. Examples from production (June 10):

```
"13 Best Things to Do in Wayzata, Minnesota (From a Local)"  → blog article title
"Business model of MLM - GSP MLM Softwares & Plugins"        → company blog post  
"Contact Us"                                                   → page header
"Account Sign In"                                              → login page title
"Whole Healt"                                                  → clinic business name
"Nervous System"                                               → service description
```

### Enforcement in the Scheduler

The scheduler (`email-send-scheduler.py`) has a name filter in its WHERE clause:

```sql
AND l.full_name IS NOT NULL
AND l.full_name !~* '^(about |account sign|business |contact us|couples therapy|event:|
  healthy mood|minnesota |nervous system|our |rezervace|snap fitnes|the |whole healt|
  women |13 best|things to do)'
AND l.full_name !~* 'mlm softwares|yogaspace'
```

### Root Cause Fix: scrape_raw → LLM Extraction

Instead of trying to filter bad names downstream, **feed raw scrapes through an LLM extraction pipeline**:

1. Scrapers save raw data to `lead_scraper.scrape_raw` (URL, title, description, body, email)
2. `scrape-extractor.py` picks up unprocessed rows in batches of 20
3. A multi-step extraction (URL path → title split → description → email local → body context) extracts the real person name
4. Clean data lands in `oliabo_leads`

See the Scrape Raw → LLM Extraction Pipeline section below for details.

### How to Update the Filter

When a new non-person name appears in the send queue, add its prefix to the scheduler's regex pattern. Common new patterns appear when a new scraper source is added.

## 🔴 CRITICAL RULE: Generic "Minnesota" City + Obituary_Deceased = Celebrity | Country Field in City Tagger

Obituary_deceased entries with `city='minnesota'` (generic state, not a specific city) turned out to be celebrity/national obituaries, not local MN people. They should never be tagged as `edina_50mi` or scheduled for local events.

**Symptoms:**
- `city` = 'minnesota' (not 'Edina', 'Minneapolis', etc.)
- `source` like '%obituary_deceased%'
- `full_name` is a known celebrity (Anthony Head, Stacey King, James Handy in production)

**Fix:** These should be removed from send queues and optionally tagged as `out_of_state` in metadata.

### Country Field in City Tagger (June 11, 2026)

The city tagger (`city-tagger.py`) now writes BOTH `metadata.region` and `metadata.country` to every tagged lead:

```json
{"region": "edina_50mi", "country": "US"}
{"region": "minnesota", "country": "US"}
{"region": "california", "country": "US"}
{"region": "ontario", "country": "Canada"}
{"region": "uk", "country": "UK"}
{"region": "australia", "country": "AU"}
```

**Why:** Brian wanted a country field so we can filter leads by nation for international prospecting.

**How it's stored** — the `oliabo_leads.metadata` JSONB column (since we can't add columns to the postgres-owned table):

```sql
UPDATE lead_scraper.oliabo_leads 
SET metadata = COALESCE(metadata, '{}'::jsonb) || '{"region": "edina_50mi", "country": "US"}'::jsonb
WHERE LOWER(city) IN ('edina','minneapolis',...)
  AND (metadata IS NULL OR metadata->>'region' IS NULL OR metadata->>'region' = '')
  AND (status IS DISTINCT FROM 'deceased')
  AND (source NOT LIKE '%obituary_deceased%');
```

**Hierarchy** (first match wins):
1. edina_50mi / US — primary target
2. mn_other / US — rest of Minnesota
3. Canada provices / Canada
4. International (UK, AU, DE, JP, etc.)
5. Other US states by abbreviation or full name
6. unknown — no city data

**Backfill:** An additional UPDATE pass adds country to existing region-tagged leads that lack it:
```sql
UPDATE lead_scraper.oliabo_leads 
SET metadata = metadata || '{"country": "US"}'::jsonb
WHERE metadata->>'region' IS NOT NULL 
  AND metadata->>'region' != ''
  AND metadata->>'region' != 'unknown'
  AND (metadata->>'country' IS NULL OR metadata->>'country' = '');
```

**Cron:** Runs daily at 7am as `oliabo-city-tagger`.

### Email Template for June 25 Edina (with national movement framing)

The June 25 Edina invite should show the full Oliabo ecosystem to build momentum:

```
Subject: You're invited to Oliabo Opportunity Night — June 25

Hi {first_name},

You're invited to Oliabo Opportunity Night — Edina's biweekly
health and wellness event.

📅 Thursday, June 25 · 6:30 - 7:30 PM
📍 People's Organic, Southdale Center, Edina

Taste premium Oliabo EVOO and try Flex on your pain areas.
Casual, no-pressure, just good people exploring what's possible.

But that's just the start. Oliabo is happening everywhere:

✨ July 9 — SPECIAL in Edina with Joe Morton, COO of Oliabo
   Product giveaways, meet & greet at 6:00 PM

✨ Chicago, Nashville, and Atlanta events coming soon!

✨ Every Tuesday — Dr. Jerry Zoom call (all are welcome)
   Join from anywhere — link upon RSVP

We're building something real. Come see what it's about.
```

This frames Oliabo as a national movement, not a local meetup. Three future touchpoints give people reasons to engage even if they can't make the immediate event.

### Other Event Templates

**Chicago (June 24, Joe Morton):**
Emphasize Joe Morton COO, product giveaways, EVOO + Flex sampling.

**Nashville/Brentwood (June 26, Joe Morton):**
Same Joe Morton + giveaways. 10am start for Atlanta (June 27).

**Dr. Jerry Zoom (Every Tuesday):**
Open to anyone outside metro areas. Low-barrier entry point.

### Event-Day Email Urgency Pattern

On the day of an event, subject lines and opening lines should emphasize **TODAY** and **TONIGHT**. People check email in the morning — give them a reason to act now, not "sometime."

Good subject: "TONIGHT: Oliabo Opportunity Night — You're First in Line"
Good opening: "Hi {name}, this is Meghan — Brian Lathe's AI assistant. You've been personally invited by Brian (US Navy Vet, AI enthusiast) to hear an opportunity before anyone else. **TONIGHT Thursday June 11 · 6:30-8pm** at People's Organic, Southdale Center, Edina."

Keep the email BRIEF — no walls of text. The event is today, they don't need a full backstory, they need a reason to show up.


## Daily Pipeline Overview

The entire lead pipeline runs on this daily schedule (CDT):

```
 6:00am  email send batch      →  Send scheduled emails for today's event
                                    (runs as oliabo-email-batch cron)
 7:00am  city-tagger.py         →  Tag newly discovered leads with region + country
                                    (runs as oliabo-city-tagger cron)
 8:00am  legacy-nationwide.py   →  Scrape all 10 Legacy.com paid-obit sitemaps
                                    (~10K obituaries/day, nationwide)
                                    (runs as oliabo-legacy-nationwide cron)
 8:30am  obit-llm-extractor.py  →  Process unprocessed raw obituaries from staging
                                    (runs as oliabo-obit-llm-extract cron)
 9:00am  obit-miner-v2.py       →  Scrape Pioneer Press obituaries (full text)
                                    (runs as oliabo-obit-miner cron)
 9:15am  obit-llm-extractor.py  →  Process Pioneer Press obituaries
                                    (runs as oliabo-obit-llm-extract second pass)

Every 30 min  extractor.py       →  Process scrape_raw → clean person data
  (6am-10pm)                       (runs as oliabo-scrape-extractor cron)
```

### Weekly
    
```
Weekly  news-trigger-scraper.py →  Search MN business news for trigger events
                                     (expansions, funding, partnerships, management changes)
```

## Related Scripts

| Script | Purpose | Cron |
|--------|---------|------|
| `~/.hermes/scripts/email-quality-manager.py` | Ingest new emails, mark bounce/inbox_full, report, role email filtering | Manual |
| `~/.hermes/scripts/email-send-scheduler.py` | Assign send orders per lead, schedule across biweekly events, next-batch query | Manual |
| `~/.hermes/scripts/email-quality-checker.py` | Duplicate detection, role email audit, suspicious domain flagging | Manual |
| `~/.hermes/scripts/email-shared-resolver.py` | Social lookup (holehe+IG) to verify shared emails → unlink | Manual |
| `~/.hermes/scripts/email-tracker.py` | HTTP open/click tracker daemon | Running |
| `~/.hermes/scripts/send-batch-emails.py` | Send personalized email batches | 6am event days |
| `~/.hermes/scripts/city-tagger.py` | Region + country tagging in metadata jsonb | 7am daily |
| `~/.hermes/scripts/legacy-nationwide.py` | Legacy.com paid-obit sitemap scraper (~10K/day) | 8am daily |
| `~/.hermes/scripts/obit-miner-v2.py` | Pioneer Press obituary scraper | 9am daily |
| `~/.hermes/scripts/obit-llm-extractor.py` | Extract deceased name + survivors from raw obits | 8:30am + 9:15am daily |
| `~/.hermes/scripts/rss-news-scraper.py` | MN business news RSS feed parser (feedparser) | Manual |
| `~/.hermes/scripts/extractor.py` | `scrape_raw` → clean person name extraction → `oliabo_leads` | Every 30 min (6am-10pm) |
| `~/.hermes/scripts/scraper.py` | Fetch URLs, save raw to `scrape_raw` | On demand |

## All Scripts Live in One Flat Directory: `/home/successbrian/pipeline/`

**WHY:** For deployment to mantis-1, mantis-2, etc., all pipeline scripts must be in ONE flat folder (no subdirectories) so `rsync -av /home/successbrian/pipeline/ mantis-N:/path/to/pipeline/` grabs everything. The `.hermes/scripts/` directory has symlinks (`ln -sf`) pointing to the real files in `pipeline/` — this keeps crons working while the canonical versions stay in the deployable folder.

```
/home/successbrian/pipeline/
├── scraper.py                  # scrape → scrape_raw
├── extractor.py                # scrape_raw → oliabo_leads
├── email-quality-manager.py    # email quality tracking + role/deceased filters
├── email-send-scheduler.py     # stagger sends across biweekly events
├── email-quality-checker.py    # find dupes & anomalies
├── email-shared-resolver.py    # social lookup for shared emails
├── city-tagger.py              # tag everything by region/country (7am daily)
├── legacy-nationwide.py        # 10K obits/day from Legacy.com (8am daily)
├── obit-miner-v2.py            # Pioneer Press obituaries (9am daily)
├── obit-llm-extractor.py       # extract survivors from obits (8:30am + 9:15am)
├── rss-news-scraper.py         # MN business news RSS
├── news-trigger-scraper.py     # trigger event discovery
├── forum-intent-monitor.py     # Reddit intent signals
├── lead-cross-enricher.py      # name → LinkedIn/email bridge
└── references/                 # strategy docs
```

To deploy: `rsync -av /home/successbrian/pipeline/ mantis-N:/path/to/pipeline/`

## Scrape Raw → LLM Extraction Pipeline (Split Architecture, June 11 2026)

**WHY:** Website scraping stores page titles as names (e.g. "13 Best Things to Do in Wayzata" instead of "Katie Kroeger"). This two-file pipeline stores raw scrapes and extracts clean person data.

**Architecture change (June 11):** The old combined `scrape-extractor.py` was split into TWO independent files so each side can scale separately. Brian specifically asked for this separation: "scrape → database" is one file, "database → LLM → database" is another.

### File 1: `scraper.py` — Fetches URLs → Raw DB Table

Scraping is a fast, dumb operation: fetch URL, strip HTML, extract emails/phones, dump everything into `lead_scraper.scrape_raw`. No parsing, no name extraction, no quality checks. Running 10 scraper instances in parallel is fine.

```bash
python3 /home/successbrian/pipeline/scraper.py --url https://example.com/about
python3 /home/successbrian/pipeline/scraper.py --searxng "yoga studio Edina MN"
```

### File 2: `extractor.py` — Raw DB Table → Clean Person Data → oliabo_leads

Extraction runs independently. Reads from `scrape_raw` at its own pace, processes in batches of 20. Multi-step extraction tries URL path → title split → description → email local part → body context. Clean data lands in `oliabo_leads`.

```bash
python3 /home/successbrian/pipeline/extractor.py              # process next batch
python3 /home/successbrian/pipeline/extractor.py --batch 50   # process 50
python3 /home/successbrian/pipeline/extractor.py --report     # queue stats
```

### Pipeline Flow

```
Scraper finds email on a page
       ↓
Saves raw data → lead_scraper.scrape_raw
  (url, page_title, description, body, email_found)
       ↓
scrape-extractor.py (batch of 20, every 30 min)
       ↓
Multi-step extraction (tries each until one works):
  1. URL path    → /about/john-smith  → "John Smith"  [80 conf]
  2. Title split → "John Smith — Co"  → "John Smith"  [75 conf]
  3. Description → "Meet John Smith"   → "John Smith"  [70 conf]
  4. Email local → john.smith@        → "John Smith"  [50 conf]
  5. Body ctx    → "Author: Katie..."  → "Katie..."    [75 conf]
  6. City + role extraction from text
       ↓
Clean person data → lead_scraper.oliabo_leads
```

### scrape_raw Table

```sql
CREATE TABLE lead_scraper.scrape_raw (
    id SERIAL PRIMARY KEY,
    url TEXT,
    page_title TEXT,
    page_description TEXT,
    raw_body TEXT,                      -- stripped HTML, first 3K chars
    emails_found TEXT[],                -- array of emails on the page
    phones_found TEXT[],
    source TEXT DEFAULT 'web_scrape',
    search_query TEXT,
    scraped_at TIMESTAMPTZ DEFAULT NOW(),
    processed BOOLEAN DEFAULT FALSE,
    llm_result JSONB,                   -- full extraction output
    llm_confidence INTEGER
);
```

### Extraction Confidence

| Score | Source | Example |
|-------|--------|---------|
| 85 | Body author pattern | "Written by Katie Kroeger" |
| 75 | Title split or URL path | "/team/raj-patel" |
| 60-70 | Description or body context | "Meet John Smith" |
| 50 | Email local part guess | "john.smith@company.com" |
| <50 | Failed - inserted for manual review | |

### Test Results (June 10, 2026)

| URL | Stored Name | Extracted | Conf |
|-----|------------|-----------|------|
| viatravelors.com/things-to-do-in-wayzata/ | "13 Best Things..." | Katie Kroeger | 85 |
| gspmlmsoftware.com/blog/business-model-of-mlm/ | "Business model of MLM..." | Raj Patel | 75 |
| doctorcaroline.com | "Whole Healt" | Dr. Caroline | 75 |

## Related References

- `references/name-validation-patterns.md` — Common non-person name patterns to filter, updated as new sources surface
- `references/email-quality-management.md` — Role email blocklist, duplicate detection SQL, send scheduling logic
- `references/obituary-prospecting.md` — Extract survivor/commenter names from obituaries for `pending_export` pipeline
