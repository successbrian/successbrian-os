# Master + Campaign Switch System (Added 2026-09-01)

## Purpose
Single source of truth for enabling/disabling all email outreach. Replaces scattered config across:
- `outreach.campaigns` status (draft/active)
- Hermes cron job states (scheduled/paused)
- System cron entries
- Individual script flags

## Schema (successbrian_os.sbos_control)

```sql
CREATE TABLE successbrian_os.sbos_control (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,  -- 'true' or 'false'
    description TEXT,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Switches seeded:
INSERT INTO successbrian_os.sbos_control (key, value, description) VALUES
  ('master_outreach_enabled', 'false', 'Global kill switch for ALL email outreach'),
  ('campaign_outreach_trafficstreemz', 'false', 'TrafficStreemz 900/day funnel'),
  ('campaign_outreach_drjerry', 'false', 'Dr. Jerry Zoom 900/day'),
  ('campaign_outreach_oliabo_edina', 'false', 'Oliabo Edina 450/day'),
  ('campaign_zoom_invites', 'false', 'Zoom queue processor (oliabo_zoom pipeline)'),
  ('campaign_edina_scheduler', 'false', 'Edina email-scheduler.py (event invites)');
```

## Logic (implemented in sbos_daily_eval.py watchdog_check)

```
effective_send = master_outreach_enabled AND campaign_<name>
```

- Master OFF + Campaign OFF → BLOCKED
- Master ON  + Campaign OFF → BLOCKED
- Master OFF + Campaign ON  → BLOCKED
- Master ON  + Campaign ON  → ALLOWED

## Watchdog Output

```
CRON WATCHDOG (15 jobs registered):
  MASTER: OFF  (master_outreach_enabled)
  outreach-trafficstreemz-select  active  runs=0 [OFF] 🚫 BLOCKED
  outreach-oliabo-select          active  runs=0 [ON]  🚫 BLOCKED
  zoom-queue-processor            paused  runs=0 [OFF] 🚫 BLOCKED
```

- `[ON]` / `[OFF]` = campaign switch state
- `🚫 BLOCKED` = effective_send is false
- Non-outreach jobs show `[ON]` (always allowed)

## Flip Commands

```bash
# Enable everything
psql -d ecosystem_central -c "UPDATE successbrian_os.sbos_control SET value='true';"

# Enable only Oliabo Edina
psql -d ecosystem_central -c "
  UPDATE successbrian_os.sbos_control SET value='true' 
  WHERE key IN ('master_outreach_enabled', 'campaign_outreach_oliabo_edina');"

# Disable all (safe state)
psql -d ecosystem_central -c "UPDATE successbrian_os.sbos_control SET value='false';"
```

## Integration Points

1. **Watchdog (5-min)** — reads switches, prints BLOCKED status
2. **4pm Evaluator** — could check switches before evaluating outreach-dependent goals
3. **Orchestrator (future)** — should skip jobs where effective_send = false
4. **outreach_sender.py** — could read master switch at startup and exit early if OFF

## Verified Behavior (2026-09-01)

All 7 verification scenarios passed:
- Master OFF → all outreach BLOCKED
- Master ON, Campaigns OFF → all outreach BLOCKED  
- Master OFF, One Campaign ON → still BLOCKED
- Master ON, One Campaign ON → that campaign NOT BLOCKED
- Reset to all OFF → safe state restored
- Evaluator continues working independently