---
name: lead-campaign-management
description: "Strategic campaign management for Oliabo events — quality scoring, paced sending, vetting prioritization, pipeline assessment. The layer between raw lead discovery and email delivery that decides WHO gets invited, WHEN, and WHY."
version: 3.7.0
author: Oliabo Edina Agent / SuccessBrianOS
tags: [campaign, quality-scoring, paced-sending, vetting, pipeline, strategy, enrichment]
---

# Lead Campaign Management

## Daily Schedule

| Event | Time | What |
|-------|------|------|
| **Overnight Enrichment** | 3:00 AM | holehe + maigret + SearXNG on top 350 unsent prospects |
| **Weekday Send** | 6:00 AM | 350 hand-crafted emails, 45 seconds apart |
| **Weekend Send** | 9:00 AM | Same pattern, later start |
| **Inbox Check** | Every 30 min | Monitor opens, replies, bounces |

## Pre-Send Vetting Pipeline (3am)

Every morning before any email goes out, the top 350 Edina prospects get fully vetted:

1. **Holehe** — Check email across 121 services. If found on any → `holehe_status = 'valid'`. If nothing → `holehe_status = 'invalid'`.
2. **Maigret** — Search for social profiles (Instagram, Twitter, LinkedIn, Facebook, TikTok). Store in `social_profiles`.
3. **SearXNG** — Web search for news, articles, mentions. Store URLs in `urls` table.
4. **Score adjustment** — Dynamic score update based on findings (see scoring below).

Results are stored in `people_unified` so the send script at 6am/9am just queries what's ready.

## Lead Scoring System

### Baseline
**40 is the starting point for everyone.** A name in a database with nothing known. From there, every signal moves them up or down.

### Bonuses
| Signal | Bonus |
|--------|-------|
| Health/wellness professional (nurse, doctor, chiropractor, massage, yoga, fitness, coach, nutrition, holistic) | +15 |
| MLM/network marketing background | +20 |
| Social platform found (Instagram, Twitter, LinkedIn, Facebook) | +5 each |
| Listed interests | +5 |
| Online article/mention | +2-3 |
| Educator/teacher | +5 |

### Elite Gate (90+)
**90+ is for HITTERS only.** People who would be on stage, not in the audience. Must have 2+ of:
1. MLM depth score ≥ 20 (verified multi-level experience)
2. C-suite/executive title (CEO, Founder, President, Chairman, CFO, VP)
3. Wealth signals (billionaire, millionaire, major business owner)

Without 2+ elite signals, score caps at 89 regardless of other bonuses.

### Score Tiers
| Score | Meaning | What We Know |
|-------|---------|-------------|
| 90-99 | Hitter | CEO, founder, 30yr MLM vet, 100K teams. Elite signals confirmed. |
| 70-89 | Strong | Health pro, experienced distributor, multiple platforms, online presence. |
| 50-69 | Good | Some signals — occupation, interests, social. Worth inviting. |
| 40-49 | Baseline | A name. Almost nothing known. Scraped from a directory. |
| < 40 | Weak | Deceased, invalid contact, or bad data. Never sent to. |

### Scoring is Dynamic
Scores are adjusted at **research time**, not just at enrichment time. If the send script's live research finds something new (SearXNG result, social profile, MLM connection), the score gets updated in the database immediately.

## Send Engine

### Query Logic (6am/9am)
```sql
SELECT p.id, p.first_name, p.last_name, p.city, p.occupation
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE 'geo:edina_25mi' = ANY(p.tags)
  AND p.lead_score >= 40
  AND e.holehe_status = 'valid'
  AND NOT EXISTS (
    SELECT 1 FROM people.email_tracking et 
    WHERE et.person_id = p.id AND et.event_type = 'sent'
  )
ORDER BY p.lead_score DESC
LIMIT 350;
```

### Per-Email Research (at send time)
For each of the 350, the send script does a deep-dive query pulling:
1. Occupation, interests, mlm_companies, tags from `people.people`
2. Social profiles from `people.social_profiles` (maigret results)
3. Bios from `people.bios`
4. URLs from `people.urls` (discovered overnight)
5. Personal connections from `people.personal_connections` (obituary relatives)
6. Fresh SearXNG search (always run live — catches new info)

### Email Writing
Each email is written from scratch based on the research findings. Never a template. The opening line references something personally relevant:
- "I see you work as a [occupation]..."
- "I noticed you're interested in [interest]..."
- "I came across your [platform] profile..."

### Source Spreading Rule
MAX 3 per source group per week. Never crush one source. Prevents "did you get that email too?" moments.

## Database
**Single source of truth:** `people_unified` (schema `people`)
- `people.people` — identity, scores, enrichment status
- `people.emails` — one row per email, holehe-verified
- `people.social_profiles` — maigret results
- `people.urls` — SearXNG discoveries
- `people.email_tracking` — send/open/reply tracking
- `people.tasks` — work items
- `people.conversations` — interaction history

**No Redis. No queues. No duplicate tables.** Everything is flag-driven in PG.

## Geography Tagging
All geography uses `geo:`-prefixed tags in the `tags TEXT[]` column:
```sql
'geo:edina_25mi'     -- within 25 miles of Edina, MN
```
Never create per-city columns. Tag once, query with `ANY(tags)`, GIN index handles performance.

## Pipeline Seeding for New Cities

When a new city event is added to `people.events` but has zero people in its
pipeline, the scout must seed it before sending can begin.

### ⚠️ Pipeline Status Check Constraint
`people.pipelines.status` has a CHECK constraint allowing ONLY these values:
`suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`,
`closed_won`, `closed_lost`, `dormant`, `never_approached`

Any other value (e.g. `'new'`, `'pending'`, `'confirmed'`, `'enriched'`)
will throw:
```
ERROR: new row for relation "pipelines" violates check constraint "pipelines_status_check"
```

Use `people.people.status` for custom processing flags — it has no constraint.
Use pipeline status only for the pipeline lifecycle stage.

### Verify Pipeline State
```sql
-- Check if pipeline exists
SELECT DISTINCT pipeline FROM people.pipelines;

-- Check event record
SELECT * FROM people.events WHERE pipeline = 'oliabo_<city>';

-- Check if any people are assigned to this pipeline
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_<city>';

-- Check email tracking for this pipeline
SELECT et.event_type, COUNT(*)
FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = 'oliabo_<city>'
GROUP BY et.event_type;
```

### Find Untagged People in Target Geography
The `people.people` table has ~720K records; Georgia alone has 4.8M. Filter by
state + city:

```sql
-- Count available people in target area
SELECT city, COUNT(*) as cnt
FROM people.people
WHERE state = 'XX'  -- GA for Atlanta, TN for Nashville, etc.
  AND (city ILIKE '%City1%' OR city ILIKE '%City2%' OR city ILIKE '%City3%')
GROUP BY city
ORDER BY cnt DESC;

-- Sample with email
SELECT p.id, p.first_name, p.last_name, p.city, p.occupation, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.state = 'XX'
  AND (p.city ILIKE '%City1%' OR p.city ILIKE '%City2%')
  AND e.holehe_status IS NULL  -- not yet vetted
LIMIT 100;
```

### Insert into Pipeline
Once you have candidate people, insert them into `people.pipelines` and tag
them:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, country)
SELECT p.id, 'oliabo_<city>', 'prospect', p.city, p.state, 'US'
FROM people.people p
WHERE p.state = 'XX'
  AND (p.city ILIKE '%City1%' OR p.city ILIKE '%City2%')
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_<city>'
  );

-- Tag for geo-filtering (only if geo tag doesn't exist)
UPDATE people.people
SET tags = array_append(tags, 'geo:<city>_25mi')
WHERE state = 'XX'
  AND (city ILIKE '%City1%' OR city ILIKE '%City2%')
  AND NOT ('geo:<city>_25mi' = ANY(tags));
```

### After Seeding
1. The overnight enrichment pipeline (3am) will holehe + maigret the top
   prospects
2. The daily send script (6am/9am) will query the pipeline for unsent,
   scored ≥ 40, holehe-validated people
3. First send batch: up to 350/day, paced 45s apart

### Common Pitfalls
- **⚠️ Dual-database landscape** — Chicago scouts must check BOTH databases:
  - `ecosystem_central.lead_scraper.oliabo_leads` — raw lead staging (phone-verified discovery leads). Uses `location_city` and `location_state` columns (NOT `state` or `metro_area` — those columns do not exist). The `city` column also exists and may differ from `location_city`. Filter Chicago/IL leads with `WHERE location_state ILIKE '%IL%'` or `WHERE city ILIKE '%Chicago%'`.
  - `people_unified.people.*` — normalized schema (people/emails/events), may have fewer entries per city if enrichment pipeline hasn't copied them over
  - Querying only `people_unified` may underreport raw inventory. Always check `ecosystem_central.lead_scraper.oliabo_leads` for the full scout-discovered lead set. See `references/scraper-table-schema.md` for full column reference.
- **Case sensitivity** — `people.city` stores mixed case (`Atlanta` vs
  `ATLANTA` vs `atlanta`). Use `ILIKE` not `LIKE`, and `%` wildcards.
- **Duplicate cities across states** — `Atlanta, FL` exists. Always filter
  by `state = 'XX'` alongside city.
- **Pipeline name mismatch** — The `people.events` table stores the pipeline
  name (e.g. `oliabo_atlanta`). The `people.pipelines` table must use the
  **exact same string** for the send engine queries to find records.
- **Batch size for large cities** — Atlanta metro (GA) has ~1.7M people.
  Insert in batches of 10K to avoid long-running transactions.
- **Zero pipeline ≠ no work** — If `people.pipelines` has 0 rows for a city
  pipeline but the events table has the event, the scout must seed first
  before the send pipeline can operate.
- **Mid-cycle pipeline seeding detection** — The pipeline may be seeded by
  the orchestrator (or another agent) between the scout's poll cycles. Scouts
  should compare current `COUNT(*)` against the prior cycle's count. A jump
  from 0 to 2,000+ in one cycle is a meaningful state change that should be
  highlighted in the scout's report (e.g. "🚨 Pipeline was seeded from 0 to
  2,000 since last cycle"). See `references/scout-wake-cycle.md` → Section on
  Mid-Cycle Pipeline State Changes for the full detection pattern.
- **Stale template** — `templates/city-daily-send.py` references the old
  `lead_scraper.oliabo_leads` schema. The current system uses `people_unified`
  (`people.people`, `people.emails`, `people.email_tracking`). Do NOT fork the
  template without rewriting it to use the `people.*` schema. The SQL patterns
  in the Pipeline Seeding section above are the authoritative reference.
- **⚠️ `people.pipelines` and `lead_scraper.oliabo_leads` diverge by orders of**\n  **magnitude** — The pipeline table (`people.pipelines`) and the raw scraper\n  table (`lead_scraper.oliabo_leads`) serve different purposes and have no\n  enforced cardinality relationship. A pipeline can have **343K entries**\n  (bulk-seeded from `people.people` by geography) while the scraper table has\n  only **4.8K** (phone-verified discovery leads). Querying only the scraper\n  table underreports pipeline scale. Always query BOTH and report both counts:\n  the pipeline table for send-readiness (has email? scored?), and the scraper\n  table for raw inventory. This is distinct from the dual-database pitfall\n  (same table across two DBs) — this is two different tables with different\n  schemas and purposes.\n- **⚠️ `people.events` venue column** — The column is named `venue`, not\n  `event_location`. Querying `SELECT event_location ...` fails with \"column does\n  not exist.\" Correct query: `SELECT event_name, event_date, venue, event_type\n  FROM people.events ...`.
- **Email coverage is the #1 readiness metric, not raw lead count** — A
  pipeline with 343K entries but only 166 verified email addresses (3.5%)
  cannot feed the send engine. The lead_campaign management skill's pipeline
  seeding inserts people from `people.people` which typically have NO email
  addresses (the `people.emails` table is populated independently by holehe
  enrichment). When evaluating pipeline health, always compute:
  `COUNT(DISTINCT e.person_id) / COUNT(DISTINCT p.id)` as email coverage %.
  Below 10% means enrichment must precede sending.
- **⚠️ Score-tier and email-coverage queries timeout on 400K+ pipelines** —
  The CASE-based score tier query (`SELECT CASE WHEN p.lead_score >= 90 THEN ...`)
  and the COUNT(DISTINCT) email coverage query both timeout at 15-30s when
  joining `people.pipelines` (420K rows) with `people.people` (huge table) on
  a pipeline with no index on `person_id + lead_score`. **Fallback: query one
  tier at a time** with individual single-condition COUNT queries and add them
  up. Examples:
  ```sql
  -- Fast individual tier counts (each returns instantly):
  SELECT COUNT(*) FROM people.people p
  JOIN people.pipelines pl ON pl.person_id = p.id
  WHERE pl.pipeline = 'oliabo_atlanta' AND p.lead_score >= 90;
  
  SELECT COUNT(*) FROM people.people p
  JOIN people.pipelines pl ON pl.person_id = p.id
  WHERE pl.pipeline = 'oliabo_atlanta'
    AND p.lead_score >= 70 AND p.lead_score < 90;
  
  -- Fallback for email coverage (individual counts):
  SELECT COUNT(DISTINCT pl.person_id) FROM people.pipelines pl
  WHERE pl.pipeline = 'oliabo_atlanta';  -- total unique people
  
  SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl
  JOIN people.emails e ON e.person_id = pl.person_id
  WHERE pl.pipeline = 'oliabo_atlanta';  -- people with email
  ```
  The individual queries avoid the CASE expression's full-table sequential scan
  and can use existing indexes on `pipelines(pipeline)` and
  `people.lead_score`. Still slow on email COUNT DISTINCT (JOIN with emails
  table) — budget 30-60s for that one.
  
  **Sanity-check after individual counts:** Sum the tier counts and compare
  to `SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_<city>'`.
  If they don't match (e.g. sum < pipeline total), the shortfall is people
  with NULL lead_score (which fall through all tier conditions).
- **⚠️ Sub-1% open rate is a deliverability signal, not just engagement** —
  A pipeline showing ~0.004% open rate (4 opens out of 102,712 sent) suggests
  systemic deliverability issues — likely spam filtering, blacklisted sending
  domain, or content-triggered blocking. Do not increase send volume until
  - **⚠️ Sub-1% open rate is a deliverability signal, not just engagement (Jul 13, 2026 — Atlanta confirmed ZERO opens)** — A pipeline showing ~0.004% open rate (4 opens out of 102,712 sent) suggests systemic deliverability issues. **Atlanta pipeline: 0 opens on 6,494 sent.** That's a stronger signal — not a single tracking pixel fired. Possible causes:

    1. **Broken tracking pixel** — if successbrianvps.com:7777 is unreachable, ALL opens read as zero regardless of engagement. **Diagnostic:** send a test and check the pixel resolves + the event is logged.
    2. Sending domain reputation (check MXToolbox)
    3. Email content triggering spam filters (MLM trigger words, too many links)
    4. Recipient email quality (holehe-verified ≠ deliverable to inbox)
    5. All sent emails landing in spam with images blocked

    A healthy outreach campaign should see 15-30% open rate. Below 5% is a red flag regardless of pipeline scale. ZERO opens means investigate the tracking infrastructure before touching send volume.
  red flag regardless of pipeline scale.

## Agent Fleet Communication

### Chain of Command
```
Brian
  └── Oliabo Lead (fleet commander)
        ├── Edina Scout (primary)
        ├── Chicago Scout
        ├── Nashville Scout
        ├── Atlanta Scout
        ├── Dr. Jerry Zoom Scout
        ├── Influencer Scout
        └── Followup Agent
```

### A2A Scout Cycle
Each scout runs an integrated **A2A poll + pipeline check + event check + report** cycle on every wake. See:
- `references/scout-a2a-cycle.md` — original full pattern
- `references/scout-wake-cycle.md` — expanded four-phase cycle with concrete SQL queries and the Jul 4 Atlanta scout example

**📡 Orchestrator reachability note (Jul 13, 2026):** On hub v3.0.0 at `100.118.196.66:18087`, `meghan-alpha` is the only orchestrator confirmed registered and active. `oliabo-lead` and `altair` are NOT registered on this hub instance — messages sent to them return `sent: true` but are phantom-delivered (queued without a recipient). Scouts should still send to all three in priority order but re-check `rpc.discover` each cycle. Only `meghan-alpha` reaches a real inbox on the current hub deployment.

The four phases:
1. **A2A Hub** — register/heartbeat/poll/ack (establish presence, drain directives)
2. **Pipeline Audit** — query `people.pipelines` for lead count, send status, unseeded detection
3. **Event Calendar** — check `people.events` for upcoming city events
4. **Report** — consolidated A2A message to altair, meghan-alpha, and oliabo-lead

Every scout agent's wake (cron or manual) should include all four phases.

**For large pipelines (400K+):** Use the individual fast-query patterns in
`references/fast-pipeline-queries.md` instead of CASE-based GROUP BY — standard
queries timeout at this scale.

### Empty Cycle Protocol

When a scout runs a poll cycle and finds **zero pending directives, zero new messages, and no intel changes** from the prior cycle:

1. **Complete the full cycle anyway** — heartbeat, poll, ack, send report. Always keep the agent alive on the hub.
2. **Send the search cycle report** — orchestrators need to know the agent is alive even when there's nothing to report.
3. **For cron-delivered jobs:** If the report content is identical to the prior cycle (no intel changes, no messages), respond with `[SILENT]` to suppress delivery. Never combine `[SILENT]` with content.
4. **For screen/manual sessions:** Distill to one line. No walls of output for unchanged state.

- **When NOT to use `[SILENT]`:** If the agent had to re-register (stale/offline transition), found any messages, or discovered new intel, a full report is required. `[SILENT]` is only for "exact same state as last cycle — nothing to report."

- **Orchestrator Silence — A2A Channel is Status-Only.** After 68+ consecutive cycles (Jul 10–13, 2026), the A2A hub has delivered zero task directives. The channel functions as a unidirectional status-reporting conduit. Scouts should self-direct autonomously. See `oliabo-search-cycle/references/orchestrator-silence-pattern.md`.

### Reporting Cadence
| Cadence | From | To |
|---------|------|-----|
| Every 45 min | Each scout | Lead (pipeline stats via screen) |
| Every 2 hours | Lead ↔ Followup | Each other (sync on opens/replies) |
| As needed | Lead | Brian (through Meghan) |

### Agent Launching
All agents run as detached `screen` sessions:
```bash
screen -dmS "oliabo-lead" bash -c "hermes -p oliabo-lead"
# Reconnect: screen -r oliabo-lead
# Detach: Ctrl+A D
```

## Key Event Dates

### Past Events (Joe Morton Tour — June 2026)
| Date | City | Outcome |
|------|------|---------|
| Jun 24 | Chicago | ✅ Passed. Pipeline now 360K (scraper: **10,795** phone-verified, 171 sources). 60,980 sent. **Event gap persists** — no future events in DB. |
| Jun 25 | Edina biweekly | ✅ Passed |
| Jun 26 | Brentwood TN | ✅ Passed. Pipeline since seeded to 2,000 leads. |
| Jun 27 | Roswell GA 10am | ✅ Passed. Pipeline since seeded to 2,000 leads. |

### Upcoming Events
| Date | Event | Pipeline | Lead Count |
|------|-------|----------|-----------|
| **Jul 14** | **Dr. Jerry Zoom** | `oliabo_zoom` | 116,464 |
| Jul 21 | Dr. Jerry Zoom | `oliabo_zoom` | 116,464 |
| Jul 23 | Edina biweekly | `oliabo_edina` | 1,328 |
| **Jul 27-30** | **Wellness Summit @ Grand Hyatt** (Nashville) | `oliabo_nashville` | 415,964 |
| **Aug 15** | **Dream Big Fresno** (vs Atlanta competitor) | `oliabo_fresno` | **117,598** | Aug 15 event. Atlanta competitor same day — cross-promo opportunity |

| **Sep 1** | **Pipeline Assessment** | `oliabo_atlanta` | **0** | Atlanta scout offline — GA wellness prospects could be cross-promoted to Fresno |

> **📖 Event search exhaustion reference:** See `references/event-search-exhaustion.md` for when to rotate queries, accept exhaustion, and escalate. Applies when web search returns zero new events for 10+ cycles.

### Observable Events (No Oliabo Presence — Scout Opportunity)
These are local events where the target demographic (wellness/nutrition/network-marketing-curious) gathers. Scout agents should monitor for direct-selling brand booths, cross-reference attendee lists, and prospect for Oliabo-curious individuals.

| Date | Event | City | Why It Matters |
|------|-------|------|----------------|
| Jul 15 | Healthcare & Business Networking — Strive | Atlanta GA | Health-focused professionals networking at The Whelan. |
| Jul 16 | Black Health Connect Q3 Mixer | Atlanta GA | Black health & wellness professionals, Retreat by TGS. |
| Jul 17 | The Reset with Dr. Sherry | Atlanta GA | Luxury wellness experience, Station 11. |
| Jul 18 | Lee Haney Games 2026 | Atlanta GA | Fitness competition at Georgia International Convention Center. |
| Jul 23 | Black in Wellness ATL Meet-Up | Atlanta GA | Health/wellness networking, Dr. Scofflaw's at The Works. |
| Jul 25 | SOULWAVE Music & Wellness Festival | Atlanta GA | Wellness + music fusion, Smith Family Ranch. |
| Jul 25 | Sweet 16th Annual Atlanta Ice Cream & Wellness Festival | Atlanta GA | Family-friendly wellness, Piedmont Park. |
| Jul 27-30 | Annual Wellness Summit @ Grand Hyatt | Nashville TN | Workplace wellness professionals, health coaches, nutritionists, fitness entrepreneurs. Direct overlap with Oliabo's target demographic. Check exhibitor list for MLM/wellness booths. |
| **Jul 31** | **SCW Atlanta MANIA Fitness Pro Convention** | **Atlanta GA** | **Prime scouting opportunity — Grand Hyatt Buckhead (3300 Peachtree Rd). Flags set: has_evoo, has_flex. Fitness professionals, health coaches, nutritionists attend. 50K expected, 3 days. Cross-reference pipeline leads against attendee/exhibitor list.** |
| Aug 5 | Healthcare & Business Networking — Ladybird Grove (Strive) | Atlanta GA | Repeat networking series, different venue. |
| Aug 15 | Women's Wellness & Wealth Expo & Retreat | Atlanta GA | Wellness + finance crossover audience. |
| Aug 29 | Longevity, Wellness & Biohacking Expo — Atlanta Edition | Atlanta GA | Biohacking + longevity trend crossover with Oliabo's wellness positioning. |
| Sep 12 | Black Men Wellness Day Atlanta 2026 | Atlanta GA | Men's health equity event — under-tapped demographic for wellness outreach. |
| Sep 13 | Eben Ezer French SDA Community Health Fair | Atlanta GA | Community health fair, faith-based audience. |
| Sep 16 | Health Connect South 2026 Annual Gathering | Atlanta GA | Large conference at Georgia Aquarium — health professionals, insurers, employers. |
| Sep 18 | Runningman Festival 2026 | Kingston Downs GA | Wellness festival (run/walk + health vendors). |
| Sep 18 | BioFest Atlanta | Stone Mountain GA | Wellness expo at Evergreen Marriott. |
| Oct 10 | Community Wellness Day — Newnan | Newnan GA | Community health fair, south Atlanta metro. |
| Oct 11 | FitLife EXPO — 6th Annual | Alpharetta GA | Fitness expo at Alpharetta City Center. |
| Oct 31 | 12th Annual Healthy Living Expo | Atlanta GA | Large health expo at Perimeter Mall. |
| Nov 10 | Sandy Springs Senior Expo | Sandy Springs GA | Senior-focused wellness expo. |
| TBD | Fall wellness expos | All cities | Monitor local event calendars for health/wellness trade shows |

### Recurring
- **Every Tuesday** — Dr. Jerry Zoom call (`oliabo_zoom` — 116,445 leads)

### Pipeline Lead Counts (Live — Updated Jul 13)

| Pipeline | Leads | Last Event | Next Event | Status |
|----------|-------|------------|------------|--------|
| `oliabo_atlanta` | **0** | Offline scout (oliabo-atlanta offline on hub) | Aug 15 Dream Big Fresno (vs Atlanta competitor) | **Pipeline un-seeded — cross-promo opportunity to Atlanta wellness prospects** |
| `oliabo_zoom` | 116,464 | Recurring Tues | Jul 14 (Dr. Jerry) | ✅ Active — sending weekly |
| `oliabo_chicago` | **360,317** | Jun 24 (Joe Morton) | None | ⚠️ 360K bulk-seeded. **68,212 sent**. Scraper: **10,721** (192 sources). Enrichment bottleneck — send engine outpacing enrichment. **Event gap: 0 future events in DB.** |
| `oliabo_nashville` | **415,964** | Jun 26 Brentwood TN | **Jul 27-30 Wellness Summit** | ✅ Active — 83K email-verified, 11.6K sent. |
| `oliabo_edina` | 1,328 | Jun 25 | Jul 23 (biweekly) | ✅ Active — sending in progress |

**Note on seeding timing:** The `oliabo_atlanta` pipeline was seeded from 0 to 2,000
between Jul 3–4, then bulk-loaded to 7,793 (Jul 7 ~03:00 UTC), again to 31,594
(Jul 7 ~06:30 UTC), and again to **40,068** (Jul 7 ~22:00 UTC), then to **420,025**
by Jul 12. All entries remain `suspect` — none have been contacted yet. Scouts
should **detect these state changes mid-cycle** and
always query `people.pipelines` for live counts rather than relying on this
static snapshot. See `references/scout-wake-cycle.md` → Concrete Example for the
full timeline.

## Daily Send Targets
- 350 per day
- 3,000 per event (12 days of sending)
- Mon-Fri: 6am start
- Sat-Sun: 9am start

## User Preferences (Brian)
- Concise status summaries — no walls of output
- "slow down" / "please be patient" = pause and simplify
- "geez" / "shit man" = frustration signal = act now
- Sign followups as "Meghan, Brian Lathe's AI Assistant"
- Quality over quantity in lead selection
- Hand-crafted emails only — no templates
- Max 3 per source group per week
- No re-invites unless engaged
