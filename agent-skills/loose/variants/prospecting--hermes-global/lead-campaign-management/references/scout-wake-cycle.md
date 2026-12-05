# Scout Wake-Up Cycle

Every time a city scout agent runs (cron or manual), it should execute four
phases in sequence. This bridges the A2A hub cycle (from `a2a-communication`)
with the pipeline assessment (from `lead-campaign-management`).

## The Four Phases

### Phase 1 — A2A Hub Cycle

Register/heartbeat/poll/ack on the A2A hub. This establishes agent presence and
drains any pending directives from orchestrators.

**Script:** Use `scripts/a2a-scout-cycle.py` from the `a2a-communication` skill,
customized with your agent's identity and orchestrators. Include `oliabo-lead`
in the ORCHESTRATORS list alongside `altair` and `meghan-alpha`.

**Output to capture:**
- Final agent status (`active` / `offline`)
- Whether re-registration was needed (Scenario B — stale agent)
- Number of pending messages
- Hub fleet health (active/total agents)

### Phase 2 — Pipeline State Audit

Query `people_unified` (PostgreSQL) for your pipeline's current lead count,
score quality distribution, email coverage, pending tasks, and email tracking activity.

**Key queries:**

```sql
-- Total people in pipeline by status
SELECT pipeline, status, COUNT(*) 
FROM people.pipelines 
WHERE pipeline = 'oliabo_<city>' 
GROUP BY pipeline, status;

-- Unsent, scored leads (ready for send pipeline)
SELECT COUNT(*) 
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
LEFT JOIN people.email_tracking et ON et.person_id = p.id AND et.event_type = 'sent'
WHERE pl.pipeline = 'oliabo_<city>'
  AND p.lead_score >= 40
  AND et.id IS NULL;

-- Score distribution (pipeline quality assessment)
-- Tells you WHO is in the pipeline, not just how many
SELECT
  CASE
    WHEN p.lead_score >= 90 THEN '90-99 (Elite)'
    WHEN p.lead_score >= 70 THEN '70-89 (Strong)'
    WHEN p.lead_score >= 50 THEN '50-69 (Good)'
    WHEN p.lead_score >= 40 THEN '40-49 (Baseline)'
    ELSE '<40 (Weak)'
  END as tier,
  COUNT(*) as cnt,
  ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) as pct
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_<city>'
GROUP BY 1
ORDER BY 1;

-- Email coverage (the single most important readiness metric)
-- A pipeline with 10K leads but 0.3% having emails is effectively unseeded
SELECT
  COUNT(DISTINCT p.id) as total_pipeline,
  COUNT(DISTINCT e.person_id) as with_email,
  ROUND(100.0 * COUNT(DISTINCT e.person_id) / NULLIF(COUNT(DISTINCT p.id), 0), 1) as email_pct
FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
LEFT JOIN people.emails e ON e.person_id = p.id
WHERE pl.pipeline = 'oliabo_<city>';

-- Email tracking summary
SELECT et.event_type, COUNT(DISTINCT et.person_id)
FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = 'oliabo_<city>'
GROUP BY et.event_type;

-- Check if pipeline needs seeding (zero rows = needs seeding)
SELECT COUNT(*) AS pipeline_size
FROM people.pipelines 
WHERE pipeline = 'oliabo_<city>';
```

**If pipeline has 0 leads**, report "UNSEEDED" — this must be resolved before
any sending can begin. Reference the Pipeline Seeding section in the
lead-campaign-management SKILL.md for SQL to seed from `people.people`.

### Phase 3 — Event Calendar Check

Check the current event calendar to determine if there's an upcoming event for
your city. The authoritative source is the event table in `lead-campaign-management`:

```sql
SELECT * FROM people.events 
WHERE pipeline = 'oliabo_<city>' 
  AND event_date >= CURRENT_DATE
ORDER BY event_date;
```

Also cross-reference the event calendar table in the `lead-campaign-management`
SKILL.md which may have more up-to-date event info than raw table data.

**Possible states:**
- **Upcoming event scheduled** — Pipeline should be active; send engine runs
- **Recent event, no upcoming** — Pipeline may be unseeded; escalation needed
- **No event and never seeded** — Scout needs directives from Lead

### Phase 4 — Structured Report

Send a consolidated report via A2A message to all orchestrators:

```python
{
    "type": "scout_wake_report",
    "agent": "oliabo-<city>",
    "pipeline": "oliabo_<city>",
    "a2a_status": "active|offline|re-registered",
    "pipeline_leads": <int>,                    # from Phase 2
    "pipeline_leads_prior": <int>,              # previous cycle count
    "pipeline_delta": <int>,                    # current - prior
    "pipeline_status": "seeded|unseeded|active|growing",
    "pipeline_quality": {                       # 🆕 score tier breakdown
        "elite_90_99": <int>,
        "strong_70_89": <int>,
        "good_50_69": <int>,
        "weak_under_40": <int>,
        "ready_to_send_ge40": <int>
    },
    "email_coverage_pct": <float>,              # 🆕 % of pipeline with email
    "emails_sent": <int>,
    "emails_opened": <int>,
    "next_event_date": "<date>|none",
    "cycle_ts": <float>
}
```

Send to: `altair`, `meghan-alpha`, `oliabo-lead`

## Software Architecture

```
┌──────────────────────────────────────────────────┐
│                 Cron Job (scout)                   │
│                                                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐        │
│  │ A2A Hub  │  │ Pipeline │  │ Web      │        │
│  │ Cycle    │─▶│ Audit    │─▶│ Research  │─▶Report│
│  └──────────┘  └──────────┘  └──────────┘        │
│       │              │              │              │
│       ▼              ▼              ▼              │
│  heartbeat     people_unified    web_search       │
│  poll          PG queries       event sites       │
│  ack                                              │
└──────────────────────────────────────────────────┘
```

## Mid-Cycle Pipeline State Changes

A pipeline's lead count can change **between** a scout's poll cycles — seeded
by the orchestrator, enriched by Vera, or bulk-loaded by an overnight process.
Scouts must detect these deltas rather than blindly reporting raw counts.

### Detection Pattern

Track the prior cycle's pipeline count. Compare on each cycle:

```sql
-- Current cycle
SELECT COUNT(*) AS pipeline_size
FROM people.pipelines WHERE pipeline = 'oliabo_<city>';
```

### What to Flag

| Delta | Meaning | Report Signal |
|-------|---------|--------------|
| 0 → 0 | Unchanged, unseeded | "Pipeline unseeded" |
| 0 → N | **Seeded mid-cycle** | "🚨 Pipeline seeded from 0 to N since last cycle" |
| N → N | Unchanged, active | "Pipeline stable at N leads" |
| N → N+M | Additional leads added | "🚨 Pipeline grew by M to total N+M" |
| N → N-M | **Pipeline shrunk** | "🚨 Pipeline dropped by M to total N-M" |

The `🚨` marker is important — orchestrators look for it in cron-delivered
reports to distinguish "nothing new" from "something changed."

### Pipeline Shrinkage — Tier-Level Analysis

When the pipeline shrinks (N → N-M), do NOT treat it as a simple negative
delta. Determine **where** the drop occurred by comparing score tier counts
against the prior cycle:

```sql
-- Compare current vs prior score tiers (run per-tier, individually)
SELECT 'Elite (90+)' as tier, COUNT(*) as cnt
FROM people.people p JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_<city>' AND p.lead_score >= 90;

SELECT 'Strong (70-89)' as tier, COUNT(*) as cnt
...
```

Then cross-reference against the prior cycle's tier counts (from the last
cycle log or report) to attribute the delta.

**Shrinkage profiles and what they mean:**

| Profile | Likely Cause | Report Signal |
|---------|-------------|---------------|
| Drop concentrated in Weak tier (<40 / NULL score) | **Pipeline cleanup** — low-quality records pruned. Quality improved. | `"cleaned"` — quality up even though raw count down |
| Drop spread proportionally across ALL tiers | **Data loss or pipeline repopulation** — records removed globally. May indicate a pipeline rebuild in progress. | `"data_loss"` — investigate whether enrichment pipeline restarted |
| Drop concentrated in Elite/Strong tiers | **Targeted pruning** — high-value leads removed intentionally. Coordinate with orchestrator. | `"pruned"` — check orchestrator directive |
| Drop isolated to Baseline tier | **Email dedup** — duplicate entries with low enrichment were merged/cleaned. | `"deduped"` — normal maintenance |

**pipeline_status values expanded to cover shrinkage:**
```
seeded|unseeded|active|growing|cleaned|data_loss|pruned|deduped
```

**Concrete example — Atlanta Jul 13, 2026:**
Pipeline dropped from 420,038 → 383,619 (-36,419, ~8.7%). Tier-level
analysis showed:

| Tier | Before | After | Delta | % of Drop |
|------|:------:|:-----:|:-----:|:---------:|
| Elite (90+) | 37,355 | 35,915 | -1,440 | 4% |
| Strong (70-89) | 2,121 | 1,755 | -366 | 1% |
| Good (50-69) | 66,684 | 62,073 | -4,611 | 13% |
| Baseline (40-49) | 144,376 | 144,333 | -43 | 0% |
| Weak (<40/NULL) | 169,502 | 139,543 | **-29,959** | **82%** |

**Diagnosis:** ~82% of the drop came from the Weak tier. The Elite/Strong
tiers shrank only slightly (proportional to the total). This is a **cleanup**
event — low-quality records were pruned, improving pipeline quality. Report
as `pipeline_status: "cleaned"`.

**Key insight:** Raw count alone misleads here. The pipeline looks smaller
but is actually healthier — the send-ready ratio (≥40 / total) improved.

### Report Payload with Delta

Include prior count and delta in the scout wake report:

```python
{
    "type": "scout_wake_report",
    "agent": "oliabo-<city>",
    "pipeline": "oliabo_<city>",
    "pipeline_leads": <current_count>,
    "pipeline_leads_prior": <prior_count>,     # 🆕
    "pipeline_delta": <current - prior>,       # 🆕
    "pipeline_status": "seeded|unseeded|active|growing|cleaned|data_loss|pruned|deduped",
    ...
}
```

## Concrete Example — Atlanta Scout (Jul 4–7, 2026)

The Atlanta scout demonstrates multiple waves of pipeline seeding within days,
showing how pipeline state changes accumulate across cycles.

### Wave 1 — Jul 4: 0 → 2,000

| Cycle Time (UTC) | Pipeline Leads | Delta | Event |
|-----------------|---------------|-------|-------|
| 12:30 | 0 | — | Agent offline, re-registered. Pipeline unseeded. |
| 14:28 | 0 | 0 | Agent active. Still unseeded. |
| **21:04** | **2,000** | **+2,000 🚨** | **Pipeline seeded between 14:28–21:04 by another agent.** |

| Phase | Cycle 1 (12:30) | Cycle 2 (14:28) | Cycle 3 (21:04) — State Change |
|-------|:---------------:|:---------------:|:------------------------------:|
| A2A Status | Active | Active | Active (re-registered) |
| Pipeline | 0 leads (UNSEEDED) | 0 leads (UNSEEDED) | **2,000 leads (SEEDED 🆕)** |
| Messages | 0 | 0 | 0 |
| Fleet | 9 active / 67 total | 8 active / 66 total | 6 active / 66 total |

### Wave 2 — Jul 7: 2,000 → 7,793 → 31,594 (Same Day)

On July 7, the pipeline was bulk-loaded TWICE in the same day:

| Cycle Time (UTC) | Pipeline Leads | Delta | Quality Signal |
|-----------------|---------------|-------|----------------|
| ~03:00 | **7,793** | **+5,793 🚨** | 27 Elite, 14 Strong, 5,803 Good/Medium, 1,949 Weak. **Only 0.36% with email.** |
| ~06:30 | **31,594** | **+23,801 🚨** | 27 Elite, 50 Strong, 29,541 Good, 1,976 Weak. **93.7% with email.** |

**Wave 2 breakdown:**
- Between the two Jul 7 cycles, the pipeline was reseeded with a better-quality import
- Email coverage jumped from 0.36% to 93.7% — a critical improvement from the send engine's perspective
- The Elite count stayed at 27 (same high-value leads persisted across imports)
- Strong tier grew from 14→50 (more vetted leads added)
- Good tier grew from 5,803→29,541 (bulk of the import)

**Key Takeaway:** Raw lead count alone can be misleading. The Jul 7 03:00 cycle had 7,793 leads but only 28 with emails — effectively unseeded for any email campaign. The Jul 7 06:30 cycle had 31,594 leads with 29,618 having a score ≥40 AND no sent record — meaning the pipeline went from unusable to send-ready within hours.

### Lessons from Both Waves

1. **Pipeline seeding can happen multiple times in the same day** — Don't assume "it was seeded yesterday, done." Re-check every cycle.
2. **Raw count is misleading without quality metrics** — Always check email coverage percentage and score distribution.
3. **`🚨` markers deltas at every cycle** — Even if the pipeline was 2,000 yesterday, a jump to 31,594 is a meaningful state change that orchestrators need to know about.
4. **Elite/Strong tiers tend to persist** — The high-value leads (27 Elite) were stable across imports; the growth came in the Good tier. This tells you the same quality leads are there, just more context/enrichment was added.

### Pitfalls

1. **A2A-only reporting is not enough** — The Lead also needs pipeline stats
   via screen injection (every 45min). The A2A hub reports are for awareness;
   the screen reports are for operational data.
2. **Zero pipeline ≠ nothing to do** — If pipeline has 0 leads, the scout
   should seed it immediately, not wait for next event. Reseeding takes time
   (holehe + maigret enrichment overnight).
3. **Web research supplements, does not replace** — Don't rely on public web
   search for upcoming Oliabo events. The internal event calendar (Phase 3
   query + skill docs) is the authoritative source.
4. **Report to all three orchestrators** — `altair` (infrastructure), 
   `meghan-alpha` (Brian's assistant), `oliabo-lead` (fleet commander). Each
   needs the same report.
5. **Pipeline count can change without a directive** — Pipeline seeding may
   be done by an orchestrator directly (bulk INSERT), an enrichment bot, or
   another scout. The polling agent may receive zero A2A messages yet find the
   pipeline count has changed. **Always compare current vs prior count** and
   flag positive deltas even when the A2A inbox is empty.
6. **Email coverage gap can make a large pipeline unusable** — A pipeline with
   7,793 leads but only 0.36% email coverage (~28 email addresses) cannot feed
   the daily send engine. Always check email coverage percentage alongside raw
   lead count. This is the #1 signal for whether enrichment is needed before
   sending can begin.
7. **⚠️ Standard score-tier and email-coverage queries timeout on 400K+
   pipelines** — The CASE-based score tier GROUP BY and the
   `COUNT(DISTINCT e.person_id) / COUNT(DISTINCT p.id)` email coverage formula
   time out at 15-60s on pipelines >400K entries when joining
   `people.pipelines` with `people.people`. **Fall back to individual
   per-tier COUNT queries** (one per score bracket) with separate
   `SELECT COUNT(DISTINCT pl.person_id)` and
   `SELECT COUNT(DISTINCT e.person_id)` calls. See
   `references/fast-pipeline-queries.md` in the `lead-campaign-management`
   skill for proven working queries and timing estimates.
