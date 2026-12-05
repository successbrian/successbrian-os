---
name: pipeline-audience-targeting
description: "Target audiences via people.pipelines in people_unified."
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Pipeline-Based Audience Targeting (people_unified)

## Trigger

Use when targeting audiences via `people.pipelines` CRM pipeline memberships in `people_unified` for MLM/affiliate funnels (Oliabo, GotBackup, GHT, Systeme.io, etc.).

## Core Concept: Pipelines = CRM Pipeline Memberships

In `people_unified`, `people.pipelines` is a CRM-style pipeline membership table:

| Column | Purpose |
|--------|---------|
| `person_id` | FK → `people.people(id)` (210M people) |
| `pipeline` | Text: `oliabo_edina`, `got_backup`, `got_traffic`, `systemeio` |
| `status` | `suspect` \| `prospect` \| `customer` \| `downline` \| `upline` \| `crossline` \| `closed_won` \| `closed_lost` \| `dormant` \| `never_approached` |
| `temperature` | `cold` \| `warm` \| `hot` |
| `lead_score` | smallint |
| `distributor_track` | boolean |

**Trigger enforces:** New entries default to `status='suspect'`.

## Skin Pipeline Architecture (Aug 15, 2026)

**Skin pipelines = umbrella overlays** on component pipelines. A person can belong to many component pipelines simultaneously, but only ONE skin pipeline at a time.

| Layer | Examples | Purpose |
|-------|----------|---------|
| **Skin** | `trafficstreemz`, `aegeanvedaflow`, `cryptostreemz` | Umbrella offer/community |
| **Component** | `got_backup`, `le_vel`, `got_traffic`, `systemeio`, `oliabo_*` | Individual products/streams |

**Skin assignment rules:**
- `aegeanvedaflow` → health-focused network marketers (aligned with GotBackup, Oliabo, Le-Vel, Neumi)
- `trafficstreemz` → open to Oliabo, but not primarily health-focused; interested in AI, crypto/forex, traffic systems, club nature
- `cryptostreemz` → crypto-focused, possibly no health interest

**Lifecycle:**
1. Person qualifies for a skin → added to skin pipeline as `suspect`
2. Skin acceptance → **REMOVE** from all component pipelines (`got_backup`, `oliabo_*`, etc.)
3. Skin rejection (`closed_lost` in skin) → **RE-OPEN** component pipelines, person returns to component-level marketing

## Current State (Aug 15, 2026)

**Active pipelines:**
| Pipeline | Status | Count |
|----------|--------|-------|
| `trafficstreemz` | suspect | 4,676,646 |
| `oliabo_zoom` | suspect | 4,932,763 |
| `oliabo_edina` | suspect | 122,382 |

**Inactive campaigns REMOVED (DELETE, not closed_lost):**
- `oliabo_atlanta` (32,517) — deleted
- `oliabo_fresno` (147,223) — deleted
- `oliabo_georgia` (4,238) — deleted
- `oliabo_nashville` (133,185) — deleted

**All closed_lost REMOVED (DELETE, no dead-end statuses):**
- 5,430 `closed_lost` records deleted (pipeline hygiene: no dead-end statuses)

**Pipeline hygiene rule:** Active pipelines only (`suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`). DELETE inactive campaigns (releases people to pool). DELETE closed_lost (no dead-end statuses).

## Pipelines to Add (TrafficStreemz Products)

| Pipeline | Type | Description |
|----------|------|-------------|
| `got_backup` | MLM/Affiliate | 6TB backup + email system ($9.97/mo) |
| `got_traffic` | MLM/Traffic | GHT click packages ($25/$125/mo) |
| `systemeio` | Affiliate/Funnel | Systeme.io (60% lifetime recurring) |
| `contactflowcrm` | SaaS | CRM free w/ TrafficStreemz |
| `crypto_forex` | Education | 2x/mo webinars |
| `trafficstreemz_trial` | Funnel | 90-day trial members |
| `trafficstreemz_paid` | Funnel | $30/mo converted members |

**Le-Vel removed** — per Brian 2026-08-14.

## Key Data Sources

| Source | Rows | Use Case |
|--------|------|----------|
| `people.people` | 210M | Core person records |
| `people.pipelines` | 76 GB | Pipeline memberships |
| `lead_scraper.oliabo_leads` | 324K | Raw Oliabo leads (99.6% phones) |
| `public.lead` | 5K | Crypto/real estate pipelines |

## Targeting Query Patterns

```sql
-- Oliabo members for TrafficStreemz upsell
SELECT p.id, p.full_name, p.email, p.phone, pl.pipeline, pl.status
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline IN ('oliabo_edina', 'oliabo_nashville', 'oliabo_zoom')
  AND pl.status IN ('suspect', 'prospect', 'customer')
  AND p.phone IS NOT NULL
LIMIT 10000;

-- Multi-pipeline intersection (when crypto_forex exists)
SELECT p.id, p.full_name, p.email, p.phone
FROM people.people p
JOIN people.pipelines pl1 ON p.id = pl1.person_id
JOIN people.pipelines pl2 ON p.id = pl2.person_id
WHERE pl1.pipeline LIKE 'oliabo_%' AND pl1.status IN ('suspect','prospect','customer')
  AND pl2.pipeline = 'crypto_forex' AND pl2.status IN ('suspect','prospect','customer');
```

## Phone-First Strategy (lead_scraper.oliabo_leads)

**99.6% have phones, 0.6% have emails** → SMS/voice first.

| Channel | Priority |
|---------|----------|
| SMS | 1 |
| Ringless voicemail | 2 |
| Live call | 3 |
| Email | 4 |

## TrafficStreemz Target Audience Table

```sql
CREATE TABLE blog_manager.trafficstreemz_target_audience (
    audience_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_table VARCHAR(50),
    source_id VARCHAR(100),
    full_name TEXT,
    phone TEXT,
    email TEXT,
    city TEXT,
    state TEXT,
    pipeline VARCHAR(100),
    pipeline_status VARCHAR(50),
    interest_oliabo INT DEFAULT 0,
    interest_gotbackup INT DEFAULT 0,
    interest_systems_leads INT DEFAULT 0,
    interest_crypto_forex INT DEFAULT 0,
    interest_mlm_network INT DEFAULT 0,
    interest_ai INT DEFAULT 0,
    composite_score INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'new',
    imported_at TIMESTAMPTZ DEFAULT NOW(),
    last_contacted_at TIMESTAMPTZ
);
```

## Scoring Logic (Example)

| Signal | Oliabo | GotBackup | Systems | Crypto | MLM |
|--------|--------|-----------|---------|--------|-----|
| In `oliabo` pipeline | +50 | +10 | +5 | 0 | +20 |
| In `got_backup` pipeline | +10 | +50 | +20 | 0 | +10 |
| In `crypto_forex` pipeline | 0 | +5 | +10 | +50 | +5 |
| In `got_traffic` pipeline | +5 | +10 | +40 | 0 | +10 |
| `mlm_signals` from social | +20 | +5 | +5 | 0 | +50 |
| Has phone | +5 | +5 | +5 | 0 | +5 |
| Has email | +5 | +5 | +5 | +5 | +5 |

## Pitfalls

- **Phone-first** — 0.6% email rate in scraped Oliabo leads.
- **Pipelines are additive** — JOIN on pipeline, not WHERE IN.
- **Status matters** — `suspect`=cold, `prospect`=warm, `customer`=hot.
- **Trigger forces `suspect`** — new entries auto-downgrade.
- **210M people table** — use `idx_pipelines_pipeline_status_personid`.
- **Le-Vel removed** — per Brian 2026-08-14.
- **Systeme.io = partner** — 60% lifetime recurring, only email affiliate partner.

## Lead-Score Distribution + "Who Am I Nurturing?" (Aug 24, 2026)

**Check the score SPREAD, never quote raw count as "qualified leads."** The
`trafficstreemz` pipeline reports 4,676,646 rows, but ALL of them carry
`lead_score >= 0.7` — an Aug 14 bulk `UPDATE 4676646` stamped everyone hot. The test:

```sql
SELECT count(*) FILTER (WHERE lead_score >= 0.7) AS hot, count(*) AS total
FROM people.pipelines WHERE pipeline = 'trafficstreemz';
-- hot == total  ->  the score discriminated nothing; it's a stamp, not a ranking.
```

A flat distribution means no ranking signal — you have a *list*, not a *score*.
Check min/max/quartiles before trusting any pipeline count for audience sizing.

**Nurture/funnel stages need a defined, reachable audience FIRST.** Brian's
correction this session — "who are you planning to nurture?" — exposed a proposed
nurture sequence with no actual object behind it. Before proposing teach/train/
qualify/nurture/close stages, confirm all three:
1. The funnel/trial table has rows (both `blog_manager.trafficstreemz` and
   `public.trafficstreemz` were 0 rows — zero trial members exist).
2. Those people are reachable — ~518K of 205M people have an email; scraped
   Oliabo leads are 99.6% phone-only.
3. A delivery channel is actually wired (email provider / SMS) — no provider means
   a nurture sequence is "a queue for a truck with no driver."
Build capture → qualification → delivery BEFORE nurture. Nurture is the last
thing to stand up, not the first.

## Related Skills

- `daily-knowledge-distill` — pipeline insights from agent dreams
- `intelligence-scouting` — builds intel DBs
- `ecosystem-orchestration` — daily fleet coordination

## References

- `references/pipeline-schema.md`
- `references/oliabo-lead-scraper-analysis.md`
- `references/trafficstreemz-targeting-strategy.md`
- `references/people-unified-ecosystem-central-integration.md`
- `scripts/import-lead-scraper-oliabo.py`
- `scripts/trafficstreemz-targeting-query.sql`