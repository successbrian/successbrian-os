---
name: pipeline-enrollment-tracking
description: Track MLM enrollments with monthly goals and genealogy.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Pipeline Enrollment Tracking — Class-Level Patterns

## What this covers
Tracking personal enrollments, downline/crossline relationships, autoship commitments, and monthly recurring enrollment goals in pipeline-based systems (Oliabo, TrafficStreemz, CryptoStreemz, etc.).

---

## Core Patterns

### 1. Monthly Recurring Goal (not cumulative)
**Goal:** N new enrollments per month (renewing each month).
- Not "accumulate to 30" — it's "30 this month, then 30 next month, etc."
- Tracking uses `date_trunc('month', enrolled_at)` grouping.
- Pace alerts: by day X, should have Y enrollments (linear or S-curve).

### 2. Personal vs Downline vs Crossline
- **Personal:** `sponsor_account_id IS NULL AND enrolled_by_user_id = <root_user_id>`
- **Downline:** `sponsor_account_id` points to account on root's team
- **Crossline:** `sponsor_account_id` points to account NOT on root's team

### 3. Pipeline Stage Tracking
Stages: `new` → `contacted` → `presented` → `followup` → `closed_won` → `closed_lost` / `nurture`
- `enrolled_at` timestamp set ONLY when stage = `closed_won`
- `autoship_status` tracks commitment: `active`, `paused`, `cancelled`

### 4. Genealogy Computation
Recursive CTE on `sponsor_account_id` builds team tree.
- `leader_level`: depth of downline (0 = no downline, 1 = has personal enrollments, 2 = downline has enrollments, etc.)
- `is_leader`: derived from personal enrollment count threshold.

---

## Schema Template (adapt per system)

```sql
CREATE TABLE {system}_pipelines (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL,
    sponsor_account_id INTEGER,  -- NULL = personal enrollment by root
    enrolled_by_user_id INTEGER NOT NULL,  -- who clicked "enroll"
    relationship_type TEXT,  -- 'personal', 'downline', 'crossline'
    product_sku TEXT DEFAULT '{PRODUCT}-AUTOSHIP-{PRICE}',
    monthly_price NUMERIC(10,2) DEFAULT {PRICE}.00,
    autoship_status TEXT DEFAULT 'active',  -- active, paused, cancelled
    enrolled_at TIMESTAMPTZ,  -- populated on closed_won
    pipeline_stage TEXT NOT NULL DEFAULT 'new',
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    CONSTRAINT uniq_lead_id UNIQUE (lead_id),
    CONSTRAINT fk_sponsor FOREIGN KEY (sponsor_account_id) REFERENCES cfcrm_accounts(id),
    CONSTRAINT fk_enrolled_by FOREIGN KEY (enrolled_by_user_id) REFERENCES cfcrm_accounts(id),
    CONSTRAINT chk_pipeline_stage CHECK (pipeline_stage = ANY (ARRAY['new','contacted','presented','followup','closed_won','closed_lost','nurture']))
);

-- Monthly personal enrollments view
CREATE OR REPLACE VIEW v_{system}_monthly_personal AS
SELECT 
    date_trunc('month', enrolled_at)::date AS month_start,
    COUNT(*) AS personal_enrollments
FROM {system}_pipelines
WHERE sponsor_account_id IS NULL AND enrolled_by_user_id = {ROOT_ID} AND enrolled_at IS NOT NULL
GROUP BY date_trunc('month', enrolled_at)
ORDER BY month_start DESC;

-- Full genealogy view
CREATE OR REPLACE VIEW v_{system}_all_enrollments AS
SELECT op.*, ca.email AS sponsor_email, cbe.email AS enrolled_by_email
FROM {system}_pipelines op
LEFT JOIN cfcrm_accounts ca ON op.sponsor_account_id = ca.id
LEFT JOIN cfcrm_accounts cbe ON op.enrolled_by_user_id = cbe.id;
```

---

## Production Tracking Integration

Add to `production_targets`:
```json
{
  "{system}_signups": {
    "target": {MONTHLY_GOAL},
    "source": "v_{system}_monthly_personal",
    "metric_name": "personal_enrollments",
    "time_bucket": "month",
    "alert_on_miss": true
  }
}
```

Alert thresholds:
- Warning: < 70% of monthly pace by day 20
- Critical: < 50% of monthly pace by day 15

---

## Pitfalls & Gotchas

1. **Foreign key to lead source table** — if lead table is in different DB (e.g., `lead_scraper.oliabo_leads`), either:
   - Drop FK and use `dblink` for imports, OR
   - Create materialized view in same DB, OR
   - Accept soft reference (no FK)

2. **Root account must exist first** — create `cfcrm_accounts` row for the person whose enrollments are "personal" before importing historical data.

3. **`enrolled_by_user_id` vs `sponsor_account_id`** — these are different:
   - `enrolled_by_user_id` = who performed the enrollment action (audit trail)
   - `sponsor_account_id` = who gets the commission/upline credit (genealogy)
   - For personal enrollments: both point to root (or sponsor_account_id = NULL)

4. **Monthly goal resets** — queries MUST filter by `date_trunc('month', enrolled_at)` to get current month only. Do NOT use cumulative counts for pacing.

5. **Historical import** — when backfilling, set `enrolled_at` to the lead's `created_at` (or actual enrollment date if known). Don't use import timestamp.

---

## Reference: Oliabo Implementation (2026-08-31)

- System: `oliabo`
- Root account: `cfcrm_accounts` id=2 (brian.lathe@outlook.com, user_id=1)
- Product: `PRIMA-AUTOSHIP-110` ($110/mo)
- Monthly goal: 30
- Table: `oliabo_pipelines` in `ecosystem_central.public`
- Views: `v_oliabo_monthly_personal_signups`, `v_oliabo_all_signups`
- Historical import: 51 deployed leads → 24 in July, 27 in June
- August 2026 target: 30 new personal enrollments