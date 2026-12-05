# Atlanta Scout Cycle — City-Specific Reference

> **Part of the oliabo-search-cycle umbrella.** This file contains Atlanta-specific lead sources, event calendar, pipeline state, and cycle observations. The shared 4-phase workflow is in the parent SKILL.md.

## Agent Identity

- **Agent ID:** `oliabo-atlanta-scout`
- **Host:** `k11-alpha`
- **Role:** `scout`
- **Pipeline:** `oliabo_atlanta`
- **Orchestrator:** `meghan-alpha` (primary), `altair` (fallback — absent long-term)

## Pipeline — Atlanta (oliabo_atlanta)

### Database Schema

The Atlanta pipeline uses `people.pipelines` in the `people_unified` database, NOT the `lead_scraper.oliabo_leads` schema. Key tables:

- `people.pipelines` — Pipeline records with FK to `people.people`
- `people.events` — Event calendar
- `people.people` — Person records
- `people.emails` — Email records (FK'd from pipelines)
- `people.phones` — Phone records (FK'd from pipelines)

**Critical distinction:** `email_id` and `phone_id` in `people.pipelines` are foreign keys. To count populated emails:

```sql
SELECT COUNT(*) FROM people.pipelines p
JOIN people.emails e ON p.email_id = e.id
WHERE p.pipeline = 'oliabo_atlanta' AND e.email IS NOT NULL AND e.email != '';
```

### Pipeline State (~/.pipeline_state.json)

```json
{"pipeline_total": 408461, "email_count": 41216, "email_pct": 10.1, "sent_count": 87713, "phone_count": 36473}
```

### Pipeline Queries

```sql
-- Total pipeline count
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';

-- Status breakdown
SELECT status, COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta' GROUP BY status ORDER BY status;

-- Recent updates (last 24h)
SELECT COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta' AND updated_at > NOW() - INTERVAL '24 hours';
```

### Event Calendar Schema (`people.events`)

Required columns: `event_name`, `event_type` (NOT NULL), `event_date`, `city`, `state`, `pipeline` (NOT NULL), `is_active`. Optional: `venue`, `address`, `speaker`, `has_speaker`, `has_giveaways`, `has_evoo` (default true), `has_flex` (default true), `special_notes` (NOT `notes`).

```sql
INSERT INTO people.events
  (pipeline, event_name, event_type, event_date, city, state, is_active, special_notes)
VALUES
  ('oliabo_atlanta', 'Event Name', 'expo', '2026-08-29', 'Atlanta', 'GA', true,
   'Notes. Source: web search YYYY-MM-DD.');
```

### Current Pipeline State (As of Jul 13, 2026 — 14:32 UTC)

**Post-Plateau** — Pipeline stable at 420,038 across 7+ consecutive cycles. Send engine active at ~1,450/h. Event calendar fully provisioned at 20 events. Bulk discovery paused — pipeline plateau protocol active.

- Pipeline total: **420,038** (stable — 7+ consecutive stable cycles; plateau protocol active)
- With email: **41,266 (9.8%)** — micro-growth (+33 since Cycle 109)
- Emails sent: **153,619** — **+5,811 in ~4h** (normal rate ~1,450/h)
- Scraper raw: **13,465** — growing slowly (+13/cycle)
- Hub queue: **135** — down from 2,112 (draining)
- Fleet: 11 known, 7→10 active (post-re-registration)
- Hub uptime: **18.6h** — no restart detected
- **Meaningful enrichment: ~93,104 (22.2%)** — enriched + migrated_clean + verified_msv + discovered (stable)
- **Healthy Living Expo date/venue discrepancy RESOLVED** — DB updated to Oct 31, Perimeter Mall (matches Eventbrite)
- **Eben Ezer Community Health Fair added to DB** between Jul 12–13 — no longer pending
- New events this cycle: **0** — calendar fully provisioned through Nov 2026

### NPI Suburb Gap-Fill — Cycle 99 Results

**43 gap suburbs** (previously < 100 NPI entries each) crawled across 14 wellness taxonomies.

| Metric | Value |
|--------|-------|
| Suburbs crawled | 43 |
| Taxonomies per suburb | 14 |
| API calls | 602 |
| Raw providers found | 3,934 |
| Newly inserted (people.people) | 1,102 |
| Seeded into pipeline | 1,102 |
| Total API time | ~7 min (with 0.35s delay) |
| Insertion interval | Every 3 suburbs (15 inserts) |

**Suburbs filled (yield ≥ 100):** Villa Rica (182), Braselton (224), Mableton (171), Hiram (182), Hampton (131), Chamblee (160), Fairburn (145), Jefferson (122), College Park (128), Jasper (163), Flowery Branch (202), Peachtree Corners (166), East Point (161), Winder (150), Grayson (141), Hoschton (114), Locust Grove (102), Morrow (153), Tyrone (105)

**Suburbs filled (yield < 100):** Jackson (68), Union City (72), Sharpsburg (96), Avondale Estates (56), Forest Park (71), Sugar Hill (94), Hapeville (59), Doraville (57), Clarkston (65), Oakwood (88), Auburn (35), Senoia (50), Holly Springs (30), Palmetto (35), Social Circle (26), Berkeley Lake (27), Zebulon (24), Oxford (14), Pine Lake (13), Temple (18), Waleska (11), Hogansville (14), Lake City (7), Lovejoy (2 — all existed)

**Pipeline seed:** `INSERT INTO people.pipelines (person_id, pipeline, status, date_entered, entry_method, city, state, lead_score, notes) SELECT p.id, 'oliabo_atlanta', 'suspect', CURRENT_DATE, 'npi_gap_fill', p.city, 'GA', 55, COALESCE('NPI ' || p.occupation, 'NPI provider') FROM people.people p WHERE p.source >= 'npi_atlanta_' AND p.source < 'npi_atlantb' AND p.state = 'GA' AND p.lead_score >= 40 AND NOT EXISTS (SELECT 1 FROM people.pipelines pl WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta');`

**⚠️ Pitfall hit this cycle:** First attempt used `source LIKE 'npi_atlanta_%'` which timed out on 200M rows. Fixed by switching to the range-scan pattern (`source >= 'npi_atlanta_' AND source < 'npi_atlantb'`). Always use range scan — never LIKE on the `source` column.

**NPI coverage now:** 87 suburbs represented (up from 44 pre-gap-fill). Remaining lowest: Lovejoy (1), Lake City (6), Waleska (7), Pine Lake (7) — natural limits for tiny towns.

### FitLife EXPO — Added to DB (Cycle 99)

**Status:** ✅ Inserted into `people.events` (id=52) on Jul 12, 2026.
**Event:** FitLife EXPO — 6th Annual
**Date:** Sunday, October 11, 2026 • 12:00–5:00 PM
**Venue:** Alpharetta City Center, Alpharetta, GA
**Prospecting value:** HIGH — health-conscious suburban audience in high-income Alpharetta. Free admission. 50+ vendors.
**SQL:** `INSERT INTO people.events (pipeline, event_name, event_type, event_date, city, state, venue, is_active, special_notes) VALUES ('oliabo_atlanta', 'FitLife EXPO — 6th Annual', 'expo', '2026-10-11', 'Alpharetta', 'GA', 'Alpharetta City Center', true, '6th annual. 50+ health/wellness vendors. Free admission. Source: web_search 2026-07-12.');`

### Enrichment Distribution (Full `people.people.status` Breakdown)

Updated Cycle 99 — 10 distinct status values across 420,025 pipeline contacts:

```sql
SELECT p.status, COUNT(*) FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
GROUP BY p.status ORDER BY COUNT(*) DESC;
```

| Status | Count | % of Pipeline | Meaning |
|--------|-------|---------------|---------|
| (null) | 174,108 | 41.6% | Bulk-seeded, no enrichment touch |
| suspect | 145,062 | 34.6% | Pipeline suspect, awaiting qualification |
| **enriched** | **43,570** | **10.4%** | ✅ Enrichment completed — social/email found |
| **migrated_clean** | **34,862** | **8.3%** | ✅ Cleaned and migrated |
| discovered | 9,635 | 2.3% | Standard discovery pipeline |
| **verified_msv** | **5,037** | **1.2%** | ✅ MSV-verified phone contacts |
| no_contact_found | 3,807 | 0.9% | No contact info available |
| new | 2,642 | 0.6% | Recently added, pending enrichment |
| bad | 155 | <0.1% | Low-quality/unusable |
| hallucinated | 45 | <0.1% | AI-hallucinated record |

**Meaningful enrichment (enriched + migrated_clean + verified_msv + discovered):** **93,104 (22.2%)**
**Enrichment ever touched (everything except NULL):** **244,815 (58.4%)**
**Needs enrichment (null + suspect):** 319,170 (76.2%) — down from 308,708 (75.6%) in prior cycle; the null pool is growing as pipeline expands faster than enrichment process.

The pipeline growth (+10.5K) outpaced enrichment processing, so the untouched pool expanded. Enrichment (Vera/MSV) is active but needs to keep pace with bulk seeding.
The pipeline is 20.4% enriched — healthy and active. The (null) pool is shrinking as Vera/MSV continue processing.

### Live Event Calendar (from `people.events` — Jul 13, 2026 14:32 UTC)

**20 events** registered in `people.events` for `oliabo_atlanta`. Events were inserted across prior cycles; some may not have individual discovery notes in this file but are confirmed present in the database. Query used:

```sql
SELECT event_name, event_date, venue, city
FROM people.events
WHERE pipeline = 'oliabo_atlanta' AND event_date >= CURRENT_DATE
ORDER BY event_date;
```

**⚠️ Column name:** The events table uses `venue` (not `venue_name`) for the venue column.

#### July 2026

| Date | Event | Venue | City |
|------|-------|-------|------|
| Jul 15 | Healthcare & Business Networking — Midtown (Strive) | The Whelan | Atlanta |
| Jul 16 | Black Health Connect Q3 Mixer | Retreat by TGS | Atlanta |
| Jul 17 | The Reset with Dr. Sherry: A Luxury Wellness Experience | Station 11 | Atlanta |
| **Jul 18** | **Lee Haney Games 2026** | **Georgia International Convention Center** | **College Park** |
| Jul 23 | Black in Wellness ATL Meet-Up | Dr. Scofflaw's at The Works | Atlanta |
| **Jul 25** | **Sweet 16th Annual Atlanta Ice Cream & Wellness Festival** | **Piedmont Park** | Atlanta |
| Jul 25 | SOULWAVE Music & Wellness Festival | Smith Family Ranch | Stockbridge |
| **Jul 31** | **SCW Atlanta MANIA Fitness Pro Convention** | **Grand Hyatt Atlanta in Buckhead** | **Buckhead** |

#### August 2026

| Date | Event | Venue | City |
|------|-------|-------|------|
| Aug 5 | Healthcare & Business Networking — Ladybird Grove (Strive) | Ladybird Grove & Mess Hall | Atlanta |
| Aug 15 | Women's Wellness & Wealth Expo & Retreat | Courtyard Marriott Atlanta Northlake | Tucker |
| Aug 29 | Longevity, Wellness & Biohacking Expo — Atlanta Edition | TBD | Atlanta |

#### September 2026

| Date | Event | Venue | City |
|------|-------|-------|------|
| Sep 12 | Black Men Wellness Day Atlanta 2026 | Venue TBD | Atlanta |
| **Sep 13** | **Eben Ezer French SDA Community Health Fair** | **851 Constitution Rd SE** | **Atlanta** |
| Sep 16 | Health Connect South 2026 Annual Gathering | Georgia Aquarium | Atlanta |
| Sep 18 | BioFest Atlanta | Evergreen Marriott Resort & Spa | Stone Mountain |
| Sep 18 | Runningman Festival 2026 | Kingston Downs | Rome |

#### October–November 2026

| Date | Event | Venue | City |
|------|-------|-------|------|
| Oct 10 | Community Wellness Day — Newnan | Courthouse Square | Newnan |
| **Oct 11** | **FitLife EXPO — 6th Annual** | **Alpharetta City Center** | **Alpharetta** |
| ⚠️ **RESOLVED** — now **Oct 31, Perimeter Mall, Atlanta** (DB updated) | **12th Annual Healthy Living Expo** | **Perimeter Mall, Atlanta** ✅ | **Atlanta** ✅ |
| Nov 10 | Sandy Springs Senior Expo | TBD | Sandy Springs |

**⚠️ Healthy Living Expo date/venue discrepancy (discovered Cycle 109, Jul 12 11:31 UTC):** The `people.events` DB has this event on **Oct 24** at **Dunwoody (venue TBD)**. Eventbrite's live listing shows **Saturday, October 31, 2026** at **Perimeter Mall, Atlanta, GA**. Two possible explanations: (a) the event's date/venue changed since the DB entry was made, or (b) a different ticketing variant (the "Expo & Symposium" version) has a separate schedule. This needs reconciliation — the authoritative source is the live Eventbrite listing, which should be treated as the truth until the orchestrator confirms otherwise. The DB row may need updating.

**Key prospecting targets:** SCW Atlanta MANIA (Jul 31, Buckhead) — fitness professionals, ideal for Oliabo recruitment. Women's Wellness & Wealth Expo (Aug 15, Tucker) — MLM-curious women. Health Connect South (Sep 16, Georgia Aquarium) — healthcare networking. **FitLife EXPO (Oct 11, Alpharetta)** — 6th annual, 50+ health/wellness vendors, 1,500+ attendees, ideal Oliabo booth prospect. **✅ Added to DB Cycle 99.**
**Low priority:** Senior Expo (Nov 10) — demographic mismatch for Oliabo recruitment.

**Previously referenced events NOT in `people.events` DB (may need insertion if still relevant):**
- Sisters By Choice Pink Ribbon Walk (Jul 18) — not in DB
- Atlanta Summer Halal Food Fest (Jul 19) — not in DB
- Fit People Meet Rooftop Pool Soirée (Jul 18, The Gathering Spot) — not in DB
- Breathe Womens Expo (Jul 25) — not in DB
- Yoga in the Park (Jul 28) — not in DB
- Atlanta Blooming Self-Care Experience (Jul 26, New Realm Brewing) — not in DB
- Piedmont Park Green Market (recurring Sat) — not in DB

### FitLife EXPO — Added to DB (Cycle 99 — Jul 12, 2026)

**Event:** FitLife EXPO — 6th Annual
**Date:** Sunday, October 11, 2026 • 12:00–5:00 PM
**Venue:** Alpharetta City Center, Alpharetta, GA (north Atlanta suburb)
**Website:** thefitlifeexpo.com
**Tickets:** Free admission (Eventbrite)
**Details:** 50+ local health/wellness vendors, free fitness classes, interactive demos, giveaways, blood drive, food drive, family fun, music, JUMBOTRON, and a Pet Parade (NEW for 2026). Organized by North Atlanta FitLife.
**Prospecting value:** HIGH — health-conscious suburban audience in high-income Alpharetta. Perfect venue for Oliabo booth/product demo. Free admission means low barrier for casual attendees.
**Discovery source:** web_search for "Atlanta fitness expo network marketing event 2026"

### Eben Ezer French SDA Community Health Fair — ✅ IN DB (Added Jul 12–13, 2026)

**Event:** Eben Ezer French SDA Community Health Fair — Annual
**Date:** Sunday, September 13, 2026 • 2:00 PM
**Venue:** 851 Constitution Rd SE, Atlanta, GA 30315
**Website:** Eventbrite (Eben Ezer French SDA Church)
**Tickets:** Free admission
**Details:** Free community health fair with health screenings, wellness resources, family fun, food, giveaways, and vendor opportunities. Organized by Eben Ezer French SDA Church.
**Prospecting value:** MEDIUM — health-conscious community audience, free admission, church-organized (community trust). Oliabo could participate as a wellness vendor.
**Discovery source:** Eventbrite "You might also like" cross-reference from Greenforest Community Health Fair search. Eventbrite surfaces related health fairs in the same metro area via recommendation sidebar.

### Hub Health Check Utility — `a2a-hub-poll.sh`

A reusable shell script at `references/atlanta/a2a-hub-poll.sh` that runs a quick hub health check (status, fleet, inbox, heartbeat) in one shot — useful between full cycles or when debugging hub connectivity:

```bash
bash /home/successbrian/.hermes/profiles/oliabo-atlanta/skills/prospecting/oliabo-search-cycle/references/atlanta/a2a-hub-poll.sh
```

### A2A Cycle Script

The umbrella skill documents the canonical script at `scripts/atlanta/oliabo-atlanta-cycle.py`. This script has full pipeline SQL queries, SequenceMatcher variant detection, enrichment signal reporting, and structured orchestrator reports. **Always use this one:**

```bash
# ✅ CANONICAL — full A2A cycle with pipeline SQL queries + variant detection + enrichment + report
python3 /home/successbrian/.hermes/profiles/oliabo-atlanta/skills/prospecting/oliabo-search-cycle/scripts/atlanta/oliabo-atlanta-cycle.py
```

**Script hierarchy (confirmed Jul 12, 2026):** The `oliabo-atlanta-cycle.py` under the umbrella skill's `scripts/atlanta/` is the canonical version. It includes: hub discovery, stale-agent re-registration, heartbeat, poll/inbox/ack, pipeline SQL queries (total, score dist, email coverage, enrichment signal, scraper total, sent count, upcoming events), SequenceMatcher variant detection, structured orchestrator report with enrichment_signal, and cycle logging. The legacy `a2a-atlanta-cycle.py` and `a2a-atlanta-cycle-full.py` references/ variants are superseded — do not use them.

### Hub Fleet States

| Agent ID | State | Since |
|----------|-------|-------|
| `altair` | Absent — durable | Jul 2026 (12+ cycles) |
| `oliabo-lead` | Absent — durable | Jul 2026 (8+ cycles) |
| `meghan-alpha` | Present — receiving reports | Jul 2026 |

**altair ambiguity (Jul 11):** `message/send` to `altair` returned `sent=true` despite `rpc.discover` showing no `altair`. Not reliable confirmation — hub may queue for unregistered IDs.

### Agent Count History
- 9 agents (stable ~19 cycles) → 10 agents Jul 11 (instagram-scraper joined)
- All active; 0 stale, 0 offline at last check

### Pipeline Plateau Protocol

When pipeline growth is flat for 5+ consecutive cycles:
1. Stop bulk discovery (compounds enrichment debt)
2. Shift to enrichment (MSV/email on phone-verified leads)
3. Rotate search queries
4. Flag `pipeline_growth_stalled`

**Plateau history:** Pipeline held at 408,461 across 13+ consecutive hours (Jul 11 17:31 → Jul 12 05:03 UTC). Bulk seeding paused during this window. **Plateau broken Cycle 98** (+10,462 to 418,923 at 05:31 UTC) — bulk seeding resumed or new data source came online. Pipeline settled at ~420,038 by Jul 13 and has been **stable for 7+ consecutive cycles** (plateau protocol active). Send engine and enrichment remain active; bulk discovery paused.

### Church Staff Directories — Proven Atlanta Sources (Updated Jul 11, 2026)

Three new Atlanta churches checked and scored for email yield:

| Church | URL | Staff Found | Emails Published | Action |
|--------|-----|-------------|------------------|--------|
| All Saints Catholic Church Dunwoody | allsaintsdunwoody.org/about-us/directory/ | 22 | 17 real person emails | **3 inserted** (max 3 per church) |
| All Saints' Episcopal Church Atlanta | allsaintsatlanta.org/about/clergy-staff/ | 24 | 24 real person emails | **3 inserted** (max 3 per church) |
| Buckhead Church | buckheadchurch.org/directory | 53 | **0 — no emails published** | Skipped — pitfall |

**Key findings:**
- All Saints Catholic Dunwoody has strong email yield (17/22). Emails are @allsaintsdunwoody.org. Staff include Director of Operations, Director of Parish Life & Events, and Director of Youth Ministry — all ideal for prospecting.
- All Saints Episcopal Atlanta is excellent — all 24 staff have @allsaintsatlanta.org emails. Real person emails include smainwaring@, ndodson@, jlockhart@ — inserted 3.
- **⚠️ Buckhead Church pitfall:** 53 staff listed by name and role on a clean directory page, but ZERO email addresses published anywhere in the HTML. No mailto: links, no email strings. The page is a "meet the team" profile page only. Do not re-scrape unless the site changes. Contact page at /contact or phone 404.814.7000 are the only options.

**Extraction technique used (all three):** Simple `curl -sL` with browser User-Agent. All Saints Catholic used section-based HTML with `<h3>` and `<a>` tags. All Saints Episcopal used a clean section+table layout. Buckhead Church used profile-card layout with no contact data.

**Source diversity:** 3 leads inserted per church (max 3 per source group per week per the source-spreading rule). Total: 6 new leads with source='atlanta_church_staff', lead_score=55, tags=['geo:atlanta_50mi'], pipeline='oliabo_atlanta'.

**Previously proven churches (from July 2026 prior cycles):**
Peachtree Church, Trinity Presbyterian, St. Thomas the Apostle (Smyrna), St. James UMC, CPC Atlanta, North Atlanta Church of Christ, Wieuca Road Baptist Church, St. Luke's Atlanta (use `/staff/` — `/about/clergy-staff/` returns Next.js 404 as of Jul 12), Gospel Hope Church, Church at Ponce & Highland, Johns Creek UMC.

Insert pattern (psycopg2, parameterized):
```python
INSERT INTO people.people 
(first_name, last_name, city, state, source, lead_score, primary_email, occupation, tags, status)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'suspect')
RETURNING id;
INSERT INTO people.emails (person_id, email, email_type, validation_status) VALUES (%s, %s, 'primary', 'pending');
INSERT INTO people.pipelines (person_id, pipeline, status, date_entered, entry_method, city, state, lead_score, notes)
VALUES (%s, 'oliabo_atlanta', 'suspect', CURRENT_DATE, 'church_directory', %s, %s, 55, %s);
```

### A2A Cycle Script History

The `oliabo-atlanta-cycle.py` (umbrella `scripts/atlanta/` path) is now the single canonical script. Legacy `a2a-atlanta-cycle.py` and `a2a-atlanta-cycle-full.py` under `references/atlanta/` are superseded. The canonical script was verified passing on Jul 12, 2026 (408K pipeline, all queries within timeout, enrichment_signal in report payload).

### Database Access

```bash
# people_unified on K11-Alpha
sudo -u postgres psql -d people_unified
# Or via PGPASSFILE in cron:
PGPASSFILE=/home/successbrian/.pgpass psql -h 127.0.0.1 -p 5432 -U memory_writer -d people_unified
```

> **Note:** `leads_db` is unreachable from Hermes cron jobs on K11-Alpha as of Jul 11, 2026.

## Event Discovery Patterns — Atlanta

### Eventbrite Cross-Reference Discovery

When searching Eventbrite for health fairs and expos, the site's "You might also like" sidebar suggests related events in the same metro area — even for events from different organizers, venues, and platforms (e.g., SimpleTix, Universe, church ticket pages). This surfaced the **Eben Ezer French SDA Community Health Fair (Sep 13)** from a search for "Greenforest Community Health Fair" — a different church's event.

**Technique:**
1. Search Eventbrite for one known health fair or wellness event
2. Scroll to the "You might also like" or "Similar events" section on the event page (not the search results page — this is a per-event-page recommendation engine)
3. Extract the titles and dates of recommended events — these are often smaller community-based health fairs not indexed by general web search
4. Verify each new event independently and add to the calendar

**Yield this cycle:** 1 new event (Eben Ezer Health Fair) from ~3 known-event page views.

### Event Date/Venue Staleness Verification

**⚠️ Observation (Cycle 109, Jul 12):** The `people.events` DB can hold stale dates and venues for events whose organizers updated details after the DB row was created. The **12th Annual Healthy Living Expo** was in the DB as **Oct 24, Dunwoody (venue TBD)**, but Eventbrite's live listing shows **Oct 31, Perimeter Mall, Atlanta** — a different date AND venue.

This is not a one-off: events can be rescheduled, moved, or expanded between DB insertion and the actual event date. A DB event created 1-2 months before the event date has a non-trivial chance of drifting.

**Verification pattern to run every cycle (or at least weekly for events within the next 60 days):**

For each event in `people.events` that is 30-60 days out (not imminent, not past):
1. **Search the event name + city** via web_search — check for official announcement, ticketing page, or news coverage
2. **If a ticketing platform page surfaces** (Eventbrite, SimpleTix, Universe, the event's own site), compare the live date/venue against the DB row
3. **If there's a discrepancy**, note it in the cycle report with both values (DB vs live) and the confidence level of the live source (Eventbrite > news article > aggregator site)
4. **Do NOT automatically UPDATE the DB** — the orchestrator manages `people.events`. Flag the discrepancy in the cycle payload so the orchestrator can decide whether to update
5. **If no live source found** after searching, the DB date is the best available data — no action needed

**Priorities for verification:**
- Events 30-60 days out (medium-term — most likely to have changed since insertion)
- Events with "TBD" venues (incomplete data is more likely to be stale)
- Events from organizers who might adjust dates (community health fairs, church events with less formal scheduling)

**Known stale/discrepant events to track:**

| Event | DB Date/Venue | Live Source Date/Venue | Status |
|-------|---------------|----------------------|--------|
| 12th Annual Healthy Living Expo | ✅ **RESOLVED** — DB updated to Oct 31, Perimeter Mall, Atlanta |

#### Pending DB Insertions (Events Discovered But Not Yet in people.events)

| Event | Date | Venue | Discovered | Days Since |
|-------|------|-------|------------|:----------:|
| Sisters By Choice Pink Ribbon Walk | Jul 18 | — | Prior cycles | Varies |
| Fit People Meet Rooftop Pool Soirée | Jul 18 | The Gathering Spot | Prior cycles | Varies |

**Removed from pending as of Jul 13:** Eben Ezer Health Fair — now in DB ✅.

### Off-Hours Web Search Productivity

Cron cycles run during off-hours (e.g., 04:00 UTC = 00:00 ET) return different result sets than peak-hour searches. Search engines surface event-aggregator pages (allevents.in, 10times.com) during off-hours more prominently. The Atlanta cycle has successfully used off-hours search to find community health fairs and smaller wellness expos that daytime searches miss. This pattern is documented in the umbrella SKILL.md (Pitfall #23).
