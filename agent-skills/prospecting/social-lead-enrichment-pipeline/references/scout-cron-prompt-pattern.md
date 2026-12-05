# AI Agent Cron Prompt Pattern — Database-Writing Agents

## The Problem

LLM agents in cron jobs (Hermes, Claude Code, etc.) naturally default to *describing* what they find rather than *writing* it to your database. A prompt like "Find 5-10 people interested in crypto" produces a nice report — not database rows.

## The Pattern

Embed the exact SQL INSERT commands directly in the cron prompt. The agent should copy-paste them (mentally) with the data substituted in.

### Required Elements

1. **Explicit connection string** — The exact psql command with host/user/database:
   ```
   psql -h /var/run/postgresql -U successbrian -d people_unified
   ```

2. **Exact INSERT template** — The exact SQL the agent should use, with placeholders:
   ```
   INSERT INTO people.people (first_name, last_name, source, tags, status)
   VALUES ('First', 'Last', 'scout-name', ARRAY['tag'], 'new');
   ```

3. **ID retrieval step** — Show how to get the person_id back (for inserting into related tables):
   ```
   psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c
   "SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' LIMIT 1;"
   ```

4. **Related table insert** — Show how to insert emails/phones using the returned ID:
   ```
   psql -h /var/run/postgresql -U successbrian -d people_unified -c
   "INSERT INTO people.emails (person_id, email, source) VALUES (ID, 'email', 'scout-name') ON CONFLICT DO NOTHING;"
   ```

### Example Prompt Template

```
You are the {NICHE} scout. Search {SOURCES} for people interested in {TOPIC}.
Find 5-10 high-quality prospects with names + emails.

For each prospect, write to the database:
1. psql -h /var/run/postgresql -U successbrian -d people_unified -c
   "INSERT INTO people.people (first_name,last_name,source,tags,status)
   VALUES ('Fn','Ln','scout-name',ARRAY['tag'],'new');"
2. psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c
   "SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;"
3. psql -h /var/run/postgresql -U successbrian -d people_unified -c
   "INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','scout-name')
   ON CONFLICT DO NOTHING;"

Skip business names. Report: how many found, how many with emails.
```

### Why This Works

- The agent sees concrete commands, not abstract goals
- The agent can pattern-match: substitute 'First'/'Last' with real names, 'email' with real emails
- ON CONFLICT DO NOTHING makes it safe to run even if the person already exists
- The report line gives the agent closure — it knows what success looks like

## Lessons from 14 Scout Cron Jobs (June 13, 2026)

The first batch of 11 Hermes AI scouts were created with vague prompts ("Find 5-10 people interested in X. Add them to the database tagged 'X'. Log.") and never fired — all had next_run_at: 4am and last_run_at: null.

The second batch (14 scouts) used the pattern above with embedded SQL. All fire every 2 hours, staggered every 4 minutes across the hour. First fires at 18:00 CDT — 6 hours after the batch was created — which is the first time the Hermes scheduler actually triggered them.

**Key lesson:** The scheduler respects the schedule expression. Old crons were `*/30 * * * *` with profiles existing but no per-profile cron files. New crons use `0 */2 * * *` (minute offset) with explicit profile parameter. The active vs. scheduled state matters — all are `enabled: true, state: scheduled`.

## Related

- See `references/active-daemons.md` for the full scout cron schedule
- See `devops/hermes-profile-management` for profile creation patterns
- This pattern works for any LLM agent with terminal/psql access — not just Hermes
