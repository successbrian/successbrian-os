# Pipeline Query Timeout Workaround (406K+ rows)

## Root Cause

The `people.pipelines` table at 406K+ rows has no index on `(pipeline, status, person_id)`. JOIN queries across `people.pipelines` × `people.people` × `people.emails` can exceed the 120s timeout in the `pg()` helper of `a2a-cycle.py`, especially on a cold cache.

**Simple COUNT(*) queries** (`SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta'`) work fine at any size.

**JOIN queries** (score tiers, with_email, MSV, sources, email_tracking) are the ones that time out.

## Detection

The `a2a-cycle.py` script will print one or more of these after Phase 1:
```
TIMEOUT: query exceeded 120s
```
The script continues gracefully — these are just printed as partial results. The report to orchestrators will contain whatever data was collected.

## Manual Fallback Procedure

When the script completes with partial pipeline stats, follow this 3-step workaround:

### Step 1: Run Individual Queries via Terminal

Each query completes in 30-90s when run solo (hot cache from the first attempt):

```bash
# Total (fast, always works)
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A \
  -c "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';"

# With email
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
JOIN people.emails e ON e.person_id = p.id AND e.email != '' AND e.email IS NOT NULL
WHERE pl.pipeline = 'oliabo_atlanta' AND pl.status IN ('suspect', 'prospect');
"

# MSV enriched
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
AND pl.status IN ('suspect', 'prospect') AND p.msv_date IS NOT NULL;
"

# Score tiers + avg
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT
  COUNT(*) FILTER (WHERE p.lead_score >= 90) as elite,
  COUNT(*) FILTER (WHERE p.lead_score >= 70 AND p.lead_score < 90) as strong,
  COUNT(*) FILTER (WHERE p.lead_score >= 50 AND p.lead_score < 70) as medium,
  COUNT(*) FILTER (WHERE p.lead_score >= 30 AND p.lead_score < 50) as weak,
  ROUND(AVG(p.lead_score)::numeric, 1)
FROM people.people p JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta' AND pl.status IN ('suspect', 'prospect');
"

# Top sources
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT source, COUNT(*) as cnt
FROM people.people p JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta' AND pl.status IN ('suspect', 'prospect') AND p.source != ''
GROUP BY source ORDER BY cnt DESC LIMIT 8;
"

# Email tracking
for evt in sent open reply; do
  psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
    SELECT COUNT(*) FROM people.email_tracking et
    JOIN people.pipelines pl ON pl.person_id = et.person_id
    WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = '$evt';
  "
done

# Events for this pipeline
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT id, event_name, event_date, city, state, is_active
FROM people.events
WHERE pipeline = 'oliabo_atlanta'
ORDER BY event_date;
"
```

### Step 2: Write Standalone Report Script

Create a report script that:
1. Discovers orchestrators via `rpc.discover`
2. Builds the payload with whatever data you collected
3. Sends to `meghan-alpha` (altair and oliabo-lead are typically absent from hub)
4. Uses single-key `"message": json.dumps(payload)` pattern to avoid HTTP 500

Key considerations:
- Use absolute paths (no `os.path.expanduser`) since Hermes cron overrides HOME
- The hub URL goes inside the file body, not the command string
- Include partial data with notes about which queries failed

### Step 3: Update Pipeline State File

After the report is sent, update the state file so the next cycle's delta detection is accurate:

```bash
STATE_FILE="/home/successbrian/.hermes/profiles/oliabo-atlanta/cycle-scripts/.pipeline_state.json"
echo '{"pipeline_total": 406619, "cycle_tag": "2026-07-10T2004TUTC", "timestamp": "2026-07-10 20:04 UTC", "consecutive_zero": 1}' > "$STATE_FILE"
```
