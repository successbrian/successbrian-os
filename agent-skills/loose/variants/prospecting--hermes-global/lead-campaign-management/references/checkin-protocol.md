# Lead Lead Scout — Hourly Check-In Protocol

## Purpose
Monitor new city scouts during their send window (6am-1pm) to ensure pacing, quality, and pipeline health. The Lead Lead Scout (Oliabo Edina) runs this as a cron job every hour.

## What It Checks
1. **A2A Status** — Is the scout heartbeating? Active/stale/offline?
2. **Invite Count** — Total `{city}_invited` leads for today
3. **Scored Leads** — IL (or relevant state) leads with quality_score > 0
4. **Available Emails** — Unsent emails joined to qualified leads

## Frequency
Cron: `0 6-14 * * *` (every hour, 6am to 2pm CT)

## Escalation
- If scout is OFFLINE on A2A → heartbeat as the scout to re-activate
- If send count is 0 at 8am → something is broken, investigate
- If error rate > 10% → pause and debug

## Template for New Scouts
```python
def checkin(scout_id, city_label, state_code):
    agents = a2a("agents/list")["agents"]
    status = agents.get(scout_id, {}).get("status", "unknown")
    sent = pg(f"SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status = '{city_label}_invited'")
    scored = pg(f"SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE quality_score > 0 AND (location_state = '{state_code}' OR inferred_state = '{state_code}')")
    print(f"{city_label}: status={status}, sent={sent}, scored={scored}")
```
