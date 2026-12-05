# Self-Funding Goal Lifecycle

Designed Jul 30, 2026 with Brian. Revenue-calibrated goals drive the entire factory.

## The Loop

```
GOAL INPUT → BUILD → SHIP → WATCH → IMPROVE → ALERT
   ↑                                                |
   └────────────── FEEDS BACK ──────────────────────┘
```

### 1. GOAL INPUT
A goal enters with throughput targets, not just a title. "Enrich 200 Dallas leads per day" — not "Enrich Dallas leads."

### 2. BUILD
Goal decomposes into projects and tasks via the orchestrator. Routed to CrewAI workers or agent profiles.

### 3. SHIP
Code enters production. The pipeline is live on systemd/cron/agent profile.

### 4. WATCH (Lyra)
NOT "is it running?" — "is it hitting the target?" Every goal gets a performance contract:

```json
{
    "goal_id": 47,
    "metric": "vera_enrich_completed",
    "target": 200,
    "window": "1 day",
    "max_stale": "2 hours",
    "alert_if_below": 0.5
}
```

### 5. IMPROVE
Goal is being met → push further. Faster? Lower errors? More cities?

### 6. ALERT
Output drops → auto-restart → SBOS task → Telegram → Altair manual fix.

## Revenue Calibration

Every goal links to a dollar figure. "500 enriched/hour = $100K/mo engine." Lyra doesn't report "throughput low" — she reports the revenue gap. The goal costing the most money gets fixed first.

## Performance Contracts Table (proposed)

```sql
CREATE TABLE goal_targets (
    id SERIAL PRIMARY KEY,
    goal_id INT REFERENCES goals(id),
    metric_name TEXT NOT NULL,
    target_value NUMERIC NOT NULL,
    target_window INTERVAL NOT NULL,
    max_stale INTERVAL NOT NULL DEFAULT '2 hours',
    alert_threshold NUMERIC DEFAULT 0.5,
    revenue_impact NUMERIC,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Separate from goals because:
- One goal may have multiple metrics
- Revenue is on the contract, not the goal
- Goals = mission. Contracts = performance requirements.
