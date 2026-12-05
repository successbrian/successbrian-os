# Pipeline Cleanup Patterns — people.pipelines CRM Hygiene

**Created:** 2026-08-14  
**Context:** TrafficStreemz pipeline integration into `people.pipelines` (76 GB table, 210M people)

---

## Pattern 1: Release People from Inactive Campaigns

**When:** Geographic/campaign-based pipelines are paused/ended (not individual rejections)

**Action:** DELETE the pipeline entries entirely — releases people back to the general pool

```sql
DELETE FROM people.pipelines
WHERE pipeline IN ('oliabo_atlanta', 'oliabo_fresno', 'oliabo_georgia', 'oliabo_nashville');
```

**Result:** 317,163 people released from 4 inactive Oliabo geographic campaigns

**Why DELETE not closed_lost:** `closed_lost` = individual said "no" / deal died. Campaign paused = people still valid prospects, just not being worked *right now*. DELETE removes the pipeline association completely — they're free for other pipelines.

---

## Pattern 2: Remove Dead-End Statuses

**When:** Any `closed_lost` records exist (legacy, test data, or actual rejections)

**Action:** DELETE all `closed_lost` records

```sql
DELETE FROM people.pipelines
WHERE status = 'closed_lost';
```

**Result:** 5,430 records removed

**Why:** Pipeline should only contain active prospects (`suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`). No dead-end statuses. If someone truly said "no" forever, they don't belong in the pipeline table at all.

---

## Pattern 3: Active-Only Pipeline Hygiene

**Standard State:** All pipeline records should be `suspect` (new), `prospect`, `customer`, `downline`, `upline`, or `crossline`

**Trigger:** `validate_pipeline_insert()` function forces new entries to `suspect` — prevents direct insertion as `prospect`/`customer`

**Cleanup Schedule:** Run monthly or when campaigns change:
1. Identify inactive pipelines (campaigns not currently running)
2. DELETE those pipeline entries (Pattern 1)
3. DELETE any `closed_lost` (Pattern 2)
4. Verify: only active pipelines with active statuses remain

---

## Pattern 4: Adding New Pipelines (TrafficStreemz)

**Required Pipelines for TrafficStreemz:**

| Pipeline | Type | Description |
|----------|------|-------------|
| `got_backup` | MLM/Backup | GotBackup members (backup + email system) |
| `le_vel` | Health/MLM | Le-Vel Thrive users |
| `got_traffic` | Traffic/MLM | GottaHaveTraffic click buyers |
| `systemeio` | Affiliate/Funnel | Systeme.io users (60% lifetime affiliate) |
| `contactflowcrm` | SaaS | ContactFlowCRM users (free w/ TrafficStreemz) |
| `crypto_forex` | Education | Crypto/forex webinar attendees |
| `trafficstreemz_trial` | Funnel | 90-day trial members |
| `trafficstreemz_paid` | Funnel | $30/mo converted members |

**Insert Pattern:** New pipelines are just text values in `pipeline` column — no schema changes needed. The trigger handles validation.

---

## TrafficStreemz Targeting Queries

```sql
-- Active Oliabo prospects for TrafficStreemz outreach
SELECT p.id, p.full_name, p.email, p.phone, pl.pipeline, pl.status
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline IN ('oliabo_edina', 'oliabo_zoom')
  AND pl.status = 'suspect'
  AND p.phone IS NOT NULL
LIMIT 10000;

-- Future: GotBackup customers (when pipeline populated)
SELECT p.id, p.full_name, p.email, p.phone
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'got_backup' AND pl.status = 'customer';
```

---

## Key Columns for Targeting

| Column | Use |
|--------|-----|
| `person_id` | Join to `people.people` (210M records) |
| `pipeline` | Filter by product/campaign |
| `status` | Filter active vs inactive |
| `temperature` | `cold`/`warm`/`hot` prioritization |
| `lead_score` | 0-32767 scoring |
| `distributor_track` | MLM distributor flag |
| `ready_close` | High-intent flag |
| `date_entered` | Recency filtering |
| `city`/`state` | Geo-targeting |

---

## Monitoring

**Weekly pipeline health check:**
```sql
SELECT pipeline, status, COUNT(*) as count
FROM people.pipelines
GROUP BY pipeline, status
ORDER BY pipeline, status;
```

**Alert if:**
- Any `closed_lost` > 0
- Any inactive pipeline has `suspect` > 0
- Active pipeline `suspect` count drops >20% week-over-week