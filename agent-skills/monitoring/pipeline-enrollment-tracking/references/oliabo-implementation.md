# Oliabo Pipeline Tracking — Production System Integration

**Added:** 2026-08-31  
**Context:** Brian's goal is 30 personal Oliabo enrollments per month (renewing monthly target, not cumulative).

## New Pipeline Metric: `oliabo_signups`

| Field | Value |
|-------|-------|
| Metric name | `oliabo_signups` |
| Target (monthly) | 30 personal enrollments |
| Target (daily pace) | ~1/day |
| Target (hourly pace) | ~0.04/hr |
| Source table | `ecosystem_central.public.oliabo_pipelines` |
| Source view | `v_oliabo_monthly_personal_signups` |
| Filter | `sponsor_account_id IS NULL AND enrolled_by_user_id = 2 AND enrolled_at >= date_trunc('month', current_date)` |

## Database Objects Created

### Table: `oliabo_pipelines`
```sql
CREATE TABLE oliabo_pipelines (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL,
    sponsor_account_id INTEGER,  -- NULL = personal (Brian direct)
    enrolled_by_user_id INTEGER NOT NULL,  -- who did the enrollment
    relationship_type TEXT,  -- 'personal', 'downline', 'crossline'
    product_sku TEXT DEFAULT 'PRIMA-AUTOSHIP-110',
    monthly_price NUMERIC(10,2) DEFAULT 110.00,
    autoship_status TEXT DEFAULT 'active',  -- active, paused, cancelled
    enrolled_at TIMESTAMPTZ,  -- set when pipeline_stage = 'closed_won'
    pipeline_stage TEXT NOT NULL DEFAULT 'new',
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    CONSTRAINT uniq_lead_id UNIQUE (lead_id),
    CONSTRAINT fk_sponsor FOREIGN KEY (sponsor_account_id) REFERENCES cfcrm_accounts(id),
    CONSTRAINT fk_enrolled_by FOREIGN KEY (enrolled_by_user_id) REFERENCES cfcrm_accounts(id),
    CONSTRAINT chk_pipeline_stage CHECK (pipeline_stage = ANY (ARRAY['new'::text, 'contacted'::text, 'presented'::text, 'followup'::text, 'closed_won'::text, 'closed_lost'::text, 'nurture'::text]))
);
```

### View: `v_oliabo_monthly_personal_signups`
```sql
CREATE OR REPLACE VIEW v_oliabo_monthly_personal_signups AS
SELECT 
    date_trunc('month', enrolled_at)::date AS month_start,
    COUNT(*) AS personal_signups
FROM oliabo_pipelines
WHERE 
    sponsor_account_id IS NULL 
    AND enrolled_by_user_id = 2  -- Brian's account ID
    AND enrolled_at IS NOT NULL
GROUP BY date_trunc('month', enrolled_at)
ORDER BY month_start DESC;
```
Returns monthly counts of Brian's personal Oliabo enrollments.

### View: `v_oliabo_all_signups`
Full genealogy view with sponsor and enrolling agent emails.

## Production Tracking Integration (to add)

Add to `production_tracker.py` TARGETS dict:
```python
"oliabo_signups": {
    "target": 30,  # monthly target
    "source": "v_oliabo_monthly_personal_signups",
    "metric_name": "personal_signups",
    "time_bucket": "month",
    "alert_on_miss": True,
},
```

Alert thresholds for monthly goal:
- Warning: < 70% of monthly pace by day 20 (i.e., < 21 signups by day 20)
- Critical: < 50% of monthly pace by day 15 (i.e., < 15 signups by day 15)

## Current State (as of 2026-08-31)
- 51 historical "deployed" leads imported as personal enrollments (enrolled_by_user_id = 2, sponsor_account_id = NULL)
- Monthly view shows: July 2026 = 24, June 2026 = 27
- August 2026: 0 (new month, tracking begins now)
- Goal: 30 new personal enrollments in August 2026