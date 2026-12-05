# Upgrade Existing, Don't Build New — Anti-Pattern

**Established Jul 27, 2026** from Brian's correction: "i hope you upgraded existing systems and did not build new" → "merge the new code into the existing and upgrade one system"

## The Rule

When solving a problem, ALWAYS check what already exists before building anything new. The ecosystem has accumulated infrastructure over months — tables, views, services, scripts, cron jobs. Most problems have an existing system that can be extended rather than replaced.

## The Pitfall: "Clean Slate" Thinking

The instinct to build fresh is wrong for this ecosystem. Every time you build a new table when an existing one could be extended, you:
- Fragment data across schemas
- Create duplicate maintenance burden
- Confuse the other agents that already know the existing system
- Waste Brian's time on unnecessary complexity

## Real Example (Jul 27)

**What I built (wrong):**
- New `lead_scraper.tracking_events` table
- New `tracking_service.py` writing to it
- New `tracking_dashboard.py` reading from it

**What already existed:**
- `public.email_recipients` — already tracked `sent_at`, `opened_at`, `clicked_at`, `open_count`, `click_count`, `bounced_at`
- `public.link_click_events` — already recorded individual clicks with IP/user_agent
- `public.vw_lead_email_tracking` — already aggregated everything into a unified view

**What I should have done:**
- `ALTER TABLE public.email_recipients ADD COLUMN agent_id TEXT, ADD COLUMN channel TEXT`
- Point the tracking endpoint at `email_recipients` and `link_click_events`
- Use the existing `vw_lead_email_tracking` as the dashboard

**Cost of the mistake:** Built 3 new things, tore down 2, rewrote 1 to use existing tables. ~30 minutes wasted.

## Pre-Build Checklist

Before creating ANY new table, service, or script:

1. **Check PostgreSQL schemas:** `\dt public.*`, `\dt lead_scraper.*`, `\dt pipeline.*`
2. **Check for existing views:** `\dv public.*`
3. **Check for existing services:** `systemctl list-units --type=service | grep -i <keyword>`
4. **Check for existing scripts:** `find /home -name "*<keyword>*" -type f 2>/dev/null`
5. **Ask:** "Can I solve this with an ALTER TABLE instead of CREATE TABLE?"
6. **Ask:** "Can I add an endpoint to an existing service instead of creating a new one?"

## The Upgrade Pattern

When extending existing infrastructure:

```sql
-- Add columns, don't create tables
ALTER TABLE existing_table ADD COLUMN IF NOT EXISTS new_field TYPE;

-- Make constraints more permissive, not more restrictive
ALTER TABLE existing_table ALTER COLUMN field DROP NOT NULL;

-- Add indexes for new access patterns
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_new_pattern ON existing_table(new_field);
```

## When Building New IS Correct

New things are justified only when:
- No existing table/structure serves the purpose at all
- The existing system is fundamentally the wrong abstraction (not just missing a column)
- Brian explicitly says "build this from scratch"
