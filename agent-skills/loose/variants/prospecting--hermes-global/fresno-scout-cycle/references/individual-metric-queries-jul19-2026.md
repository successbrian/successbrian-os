# Individual Metric Queries Pattern - Jul 19, 2026 Execution

## Performance Finding
When querying the oliabo_fresno pipeline (117,598 leads), individual timed queries perform better than combined scripts. Combined scripts with multiple JOINs timed out on the MLM consultant query during cron execution.

## Working Query Patterns

### Fast Individual Queries (30s timeout each)
```bash
# Pipeline total - instant
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';"

# Email coverage CA-only - instant
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL AND UPPER(p.state) IN ('CA');"

# Wellness leads CA-only - instant
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) IN ('CA') AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%');"

# MLM consultants CA-only - instant
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) IN ('CA') AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%' OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%' OR p.occupation ILIKE '%plexus%' OR p.occupation ILIKE '%itworks%' OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%dottera%' OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%' OR p.occupation ILIKE '%mlm%');"

# Out-of-state contamination - instant
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) NOT IN ('CA');"
```

## Score Tier Queries (Large Pipeline Pattern)
For lead_score queries on large pipelines, query tiers individually to avoid timeout:
```bash
# Prospects 70-89 - returns instantly
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND pl.lead_score >= 70 AND pl.lead_score < 90 AND UPPER(p.state) IN ('CA');"

# Prospects 90+ - instant
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND pl.lead_score >= 90 AND UPPER(p.state) IN ('CA');"
```

## Cross-City Pipeline Checks
```bash
# Atlanta pipeline - always verify before cross-promo messaging
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';"

# Nashville pipeline - for comparison
psql -U successbrian -d people_unified -t -A -F , -c "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville';"
```

## Event Queries (Same-Day Conflict Detection)
```bash
# Aug 15 events - check for competitor conflicts
psql -U successbrian -d people_unified -t -A -F , -c "SELECT event_name, event_date, city, state FROM people.events WHERE event_date = '2026-08-15';"

# Chicago event intel (speakers repeat)
psql -U successbrian -d people_unified -t -A -F , -c "SELECT event_name, event_date, city, state FROM people.events WHERE city ILIKE '%chicago%' AND state = 'IL';"
```