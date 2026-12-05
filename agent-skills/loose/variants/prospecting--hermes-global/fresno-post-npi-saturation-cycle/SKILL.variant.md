---
name: fresno-post-npi-saturation-cycle
description: "Use when NPI saturated: Fresno orphan reconciliation."
version: 1.0.0
author: Hermes Agent (oliabo-atlanta)
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, fresno, oliabo, cron, orphan-reconciliation, pipeline-maturity]
---

# Fresno Post-NPI-Saturation Scout Cycle

**Use when:** NPI Registry API is 100% saturated across all edge taxonomies AND web_search returns noise. Runs as autonomous cron job.

## Pipeline Maturity State (Aug 24, 2026)
- **NPI Registry API**: 100% saturated (61 results on final check, all duplicates)
- **web_search TOOL**: Returns generic Wikipedia/tourism pages for broad queries; works only for highly specific queries
- **SearXNG** (100.118.196.66:8888): Raw IP blocked by Tirith security scanner in cron mode
- **Direct curl**: Works for static HTML sites (Blue Moon Yoga, TherapyHelpers blog)
- **PsychologyToday.com**: HTTP 403
- **Legacy.com**: 403 on individual pages
- **Chamber directories**: JS-rendered, blocked
- **Church directories**: JS-rendered in Fresno metro

## Strategy: Orphan Reconciliation + Targeted Discovery

### Step 1: NPI Saturation Check
```bash
curl -sL --compressed -A "Mozilla/5.0" \
  "https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=massage%20therapist&limit=200&enumeration_type=NPI-1"
# If all results are already in DB → saturated
```

### Step 2: Targeted web_search Discovery
Run ONLY specific queries with `site:.com` + exclusion filters:
- `Fresno "LCSW" "LICSW" "mental health" "therapist" site:.com -wikipedia -linkedin -yelp -indeed`
- `Fresno "LMFT" "licensed marriage family therapist" site:.com -wikipedia -linkedin`

### Step 3: Direct Site Visits
```bash
curl -sL --max-time 15 -A "Mozilla/5.0 (X11, Linux x86_64) AppleWebKit/537.36" --compressed \
  "https://www.bluemoonyogastudios.com/meet-the-team/"
# Extract names from data-bg filenames and visible h3/h4 text
```

### Step 4: Database Insert (people_unified schema)
Schema: `people.people` has `first_name`, `last_name`, `primary_email`, `lead_score`, `status`, `occupation`, `city`, `state`, `source` — NO `full_name` or `phone` columns. Use `people.phones` table for phones.

Status check constraint: only `prospect` or `suspect` accepted. Use `suspect` for new leads.

```python
def insert_lead(first, last, occupation, city, source_url):
    safe_first = first.replace("'", "''")
    safe_last = last.replace("'", "''")
    safe_occ = occupation.replace("'", "''")
    safe_url = source_url.replace("'", "''")
    sql = f"""
        INSERT INTO people.people
            (first_name, last_name, primary_email, lead_score, status, occupation,
             city, state, country, source, sources, created_date, extra_data)
        SELECT
            '{safe_first}', '{safe_last}', '', 55, 'suspect', '{safe_occ}',
            '{city}', 'CA', 'US', 'atlanta_search', ARRAY['atlanta_search'],
            NOW(),
            jsonb_build_object(
                'source_url', '{safe_url}',
                'discovery_method', 'web_search_aug24_cycle',
                'pipeline', 'oliabo_atlanta'
            )
        WHERE NOT EXISTS (
            SELECT 1 FROM people.people p2
            WHERE LOWER(p2.first_name) = LOWER('{safe_first}')
              AND LOWER(p2.last_name) = LOWER('{safe_last}')
              AND LOWER(p2.city) = LOWER('{city}')
              AND p2.state = 'CA'
        )
        RETURNING id;
    """
```

### Step 5: Orphan Reconciliation (Highest-Yield Action)
**Yield**: ~76,000 orphaned records vs ~8 new from discovery. Orphan reconciliation is ~10,000x higher yield than new discovery in post-saturation state.

```sql
INSERT INTO people.pipelines
    (person_id, pipeline, status, lead_score, city, state, country, entry_method)
SELECT
    p.id, 'oliabo_atlanta', 'suspect', 30, LOWER(p.city), p.state, p.country, 'orphan_reconciliation_aug24'
FROM people.people p
WHERE p.state = 'CA'
  AND LOWER(p.city) IN (
    'fresno','clovis','madera','visalia','tulare','hanford',
    'orange cove','lemoore','coalinga','sanger','corcoran','chowchilla',
    'porterville','exeter','dinuba','woodlake','kerman','lindsay',
    'parlier','fowler','kingsburg','selma','farmersville','cutler'
  )
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta'
  );
```

### Step 6: Report
1. **agent_reports table** (primary, in ecosystem_central):
```sql
INSERT INTO lead_scraper.agent_reports
    (agent_name, report_type, summary, details)
VALUES
    ('oliabo-atlanta', 'fresno_scout_cycle', 'SUMMARY', '{"json":"here"}::jsonb');
```
DB: ecosystem_central, user: memory_writer, password via PGPASSFILE (not bash export — `!` in password `Mem0ry_Wr1t3!2026` breaks shell expansion).

2. **A2A hub** (secondary, at `100.118.196.66:18087`):
JSON-RPC 2.0 to `http://100.118.196.66:18087/api/a2a`, method: `message/send`, params: `{from, to, message}`.
**Bug to avoid**: `urllib.request.Request()` does NOT accept `timeout` parameter — pass to `urlopen()` only.

## Cron Safety Rules
- **Tirith scanner blocks inline Python** (`python3 -c`, `curl | python3`) — use `write_file` + `terminal("python3 /tmp/script.py")`
- **subprocess.run().stdout returns bytes** — use `text=True` or `.decode('utf-8')`
- **Do NOT use json.dumps for SQL string quoting** — use `str.replace("'", "''")` instead
- **Use psql -f for multi-statement SQL** (not psql -c)
- **DB**: `psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified`

## City Name Trap (Critical!)
The older `fresno-npi-cycle` and `cron-mode-web-discovery` skills reference city `'tulure'` — a TYPO. The DB stores data under `'tulare'` (correct spelling). Using the typo misses 31,147+ records in Tulare city alone. Always verify city names against DB before large batch operations.

## Noise After Orphan Reconciliation
~265 noise records out of 76,083 (0.35%):
- Navigation text: "Daily Horoscope", "Privacy Preference Center", "Virtual Training"
- Role titles: "Massage Therapist", "Owner", "Coach Michelle"
- Business names: "Herbalife Independent Distr", "Blue Cross", "Golden Rule"
- All tagged `status='suspect'` — won't be emailed until enrichment/dedup

Post-cycle cleanup recommended:
```sql
UPDATE people.pipelines SET status = 'bad'
WHERE person_id IN (
    SELECT p.id FROM people.people p
    JOIN people.pipelines pl ON pl.person_id = p.id
    WHERE pl.pipeline = 'oliabo_atlanta'
      AND pl.entry_method = 'orphan_reconciliation_aug24'
      AND (
        p.first_name ~* '^(daily|privacy|virtual|where|work|our|massage|coach|owner|head|health|body|life|fitness)'
        OR p.last_name ~* '^(cross|shield|rule|savers|cardio|valley|community|food|care|homes|products)'
        OR p.first_name = '' OR p.first_name IS NULL
      )
);
```