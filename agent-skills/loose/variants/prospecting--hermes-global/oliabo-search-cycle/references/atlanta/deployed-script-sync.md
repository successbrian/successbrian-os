# Deployed Script Version Sync

**Discovered:** Jul 11, 2026 — during a cron search cycle run

## The Problem

The skill directory at `~/.hermes/skills/prospecting/atlanta-search-cycle/scripts/a2a-atlanta-cycle.py` and the profile's deployed copy at `~/.hermes/profiles/oliabo-atlanta/scripts/a2a-atlanta-cycle.py` are **not automatically synchronized**. Cron executes the profile-deployed copy. When the skill version gains new capabilities, the deployed version stays stale.

## Detecting a Mismatch

The header title on the first line of output reveals which version ran:

| Output header | Source |
|---|---|
| `=== OLIABO ATLANTA SEARCH CYCLE — ...` | Skill version (newer — has pipeline queries, event listing, post-cycle checks) |
| `=== A2A Scout Cycle — oliabo-atlanta ...` | Deployed profile version (older — lacks pipeline/event queries) |

## Features Present in Skill Version but Missing from Deployed Version

- Pipeline status queries (`SELECT COUNT(*) FROM people.pipelines ...`)
- Status breakdown (`SELECT status, COUNT(*) ... GROUP BY status`)
- Event listing from `people.events`
- Hub status telemetry (`hub/status` integration)
- Post-cycle checks (referenced `post-cycle-check.py`)

## Sync Procedure

```bash
# Copy main cycle script
cp ~/.hermes/skills/prospecting/atlanta-search-cycle/scripts/a2a-atlanta-cycle.py \
   ~/.hermes/profiles/oliabo-atlanta/scripts/a2a-atlanta-cycle.py

# Also copy post-cycle-check if it exists
cp ~/.hermes/skills/prospecting/atlanta-search-cycle/scripts/post-cycle-check.py \
   ~/.hermes/profiles/oliabo-atlanta/scripts/post-cycle-check.py
```

## post-cycle-check.py Not Deployed

When the main cycle script is an old version or `post-cycle-check.py` is missing from the profile, run pipeline queries directly via `psql`:

```bash
# Total pipeline count
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A \
  -c "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';"

# Status breakdown
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A \
  -c "SELECT status, COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta' GROUP BY status ORDER BY status;"

# Event listing
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A \
  -c "SELECT id, event_name, event_date, city, state, is_active FROM people.events WHERE pipeline = 'oliabo_atlanta' ORDER BY event_date;"
```
