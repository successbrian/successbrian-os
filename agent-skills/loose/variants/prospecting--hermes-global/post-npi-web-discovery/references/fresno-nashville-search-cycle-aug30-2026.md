# Fresno Nashville Search Cycle — August 30, 2026
## Dream Big Fresno Event Prep (Aug 15, 2026)

### Session Overview
- **Agent:** oliabo-fresno
- **Source:** nashville_search
- **Pipeline:** oliabo_nashville
- **Target:** Fresno metro + 75-mile radius for Dream Big Fresno (Aug 15, 2026)
- **Event Competition:** Women's Wellness & Wealth Expo & Retreat (Atlanta, GA, Aug 15)

### Key Results
- **Pipeline before:** 882,117 leads
- **Pipeline after:** 882,120 leads (+3 net new)
- **NPI saturation:** 99.9% (0 new from 1,499 fetched in spot check)
- **Web discovery:** 89 names checked, 3 new leads inserted
- **Orphan reconciliation:** 0 (already fully reconciled)

### Working Web Discovery Sources

#### 1. Blue Moon Yoga & Wellness
- **URL:** https://www.bluemoonyogastudios.com/meet-the-team/
- **Extraction patterns:**
  - HTML `<h2>` tags for instructor names
  - `data-bg="[^"]*([A-Z][a-z]+-[A-Z][a-z]+)"` for filename-based names
  - JSON-LD `"name":"First Last"` in script tags
- **Results:** 58 instructor names found, 0 new (all existing in DB)
- **Sample names:** Ali Thurner, Bri Merritt, Britney Easton, Chris Ray, etc.
- **Contact info:** hello@bluemoonyogafresno.com (shared email)

#### 2. Four Corners Yoga
- **URL:** https://www.fourcornersyoga.com/our-team
- **Extraction patterns:**
  - HTML `<h[1-6]>` headings
  - Name patterns in `<p>` tags
- **Results:** 16 instructor names found, 1 new (Ricki Lynn Beckett)
- **New lead:** Ricki Lynn Beckett (yoga instructor)

#### 3. Meetup.com
- **URLs:** 
  - https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords=wellness
  - https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords=fitness
  - https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords=networking
  - https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords=entrepreneur
- **Extraction patterns:**
  - `__NEXT_DATA__` JSON script tag
  - JSON-LD `application/ld+json` script tags
  - Regex: `"name":"([A-Z][a-z]+ [A-Z][a-z]+)"`
- **Results:** 15 organizer names found, 2 new
- **New leads:** 
  - Elisabeth Markus (event organizer)
  - Andres Hernandez (community organizer)
- **Note:** Filter out business names like "Wellness Toastmasters"

#### 4. Other Sources Checked (No Results)
- Annewdawn.massagetherapy.com - Site structure changed, no usable data
- Rootedheart.yoga - International focus only, no local instructors
- BBB.org directories - JS-rendered, no accessible profile links
- Healthgrades - Requires individual profile clicks, not efficient for bulk

### Technical Implementation

#### File-Based Script Execution (Tirith Compliant)
```python
# REQUIRED for cron mode - Tirith blocks inline Python
# 1. Write script to disk
write_file(path='/tmp/fresno_discovery_aug30.py', content='''
    # Full Python script here
    import subprocess, json, etc.
    # ... discovery logic ...
''')
# 2. Execute file (not stdin/pipe)
terminal(command='python3 /tmp/fresno_discovery_aug30.py')
```

#### Database Access Pattern
```python
# people_unified (INSERT/SELECT/UPDATE via successbrian with socket auth)
cmd = ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
       '-d', 'people_unified', '-tA', '-c', sql]

# ecosystem_central (INSERT/SELECT/UPDATE via memory_writer with TCP)
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
cmd = ['psql', '-h', '127.0.0.1', '-U', 'memory_writer',
       '-d', 'ecosystem_central', '-tA', '-c', sql]
```

#### Bulk Insert Pattern (Staging Table)
```sql
BEGIN;
DROP TABLE IF EXISTS _stage_fresno_aug30;
CREATE UNLOGGED TABLE _stage_fresno_aug30 (
    first_name text, last_name text, city text, state text,
    occupation text, source text, lead_score smallint,
    status text, extra_data jsonb, created_date timestamptz
);
INSERT INTO _stage_fresno_aug30 VALUES 
  ('First','Last','Fresno','CA','occupation','nashville_search',55,'suspect','{"npi":"1234567890"}'::jsonb,NOW()),
  ...;

INSERT INTO people.people (...)
SELECT s.first_name, s.last_name, s.city, s.state, s.occupation, s.source, 
       s.lead_score, s.status, s.extra_data, s.created_date
FROM _stage_fresno_aug30 s
WHERE NOT EXISTS (
    SELECT 1 FROM people.people p
    WHERE p.source = 'nashville_search'
      AND LOWER(p.first_name) = LOWER(s.first_name)
      AND LOWER(p.last_name) = LOWER(s.last_name)
      AND LOWER(p.city) = LOWER(s.city)
      AND p.state = 'CA'
)
ON CONFLICT DO NOTHING;

-- Link to pipeline
INSERT INTO people.pipelines (person_id, pipeline, status, ...)
SELECT p.id, 'oliabo_nashville', 'suspect', ...
FROM people.people p
WHERE p.source = 'nashville_search' AND p.created_date >= NOW() - INTERVAL '5 minutes'
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pl 
                  WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_nashville');

DROP TABLE _stage_fresno_aug30;
COMMIT;
```

### Performance Optimizations
1. **Source-filtered queries:** Always filter by source when checking people.people (uses idx_people_source index)
2. **City-filtered dedup:** Check LOWER(city) = LOWER('fresno') for fast lookups
3. **NPI-based dedup:** Check extra_data->>'npi' for fastest deduplication
4. **Batch processing:** Process leads in batches of 500-1000 to avoid transaction bloat

### Quality Assurance
- **Real person validation:** Reject role-based names (Owner, Manager, Coach, etc.)
- **Name format:** Require first/last name pattern with title case
- **Length limits:** 2-25 chars for first name, 2-35 for last name
- **Character validation:** Alpha + hyphen/apostrophe only
- **Garbage filtering:** Reject if name matches role/location/business terms

### Recommendations for Next Cycle
1. **Focus on enrichment:** Apply Meghan's people-scout system to existing leads
2. **Target high-score prospects:** lead_score ≥ 50 for outreach prioritization
3. **Verify contact info:** Check primary_email and phones tables for completeness
4. **Monitor engagement:** Track email opens/clicks for quality scoring
5. **Consider geographic expansion:** Add extended 75-mile radius cities if needed

### Files Created During Session
- /tmp/fresno_nashville_v2.py - Main discovery cycle script
- /tmp/insert_web_leads.py - Web discovery lead insertion
- /tmp/npi_spot_simple.py - NPI saturation spot check
- /tmp/send_a2a.py - A2A message delivery script

### Verification Commands
```bash
# Check pipeline size
psql -h /var/run/postgresql -U successbrian -d people_unified -tA -c "
  SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville';
"

# Check Fresno metro leads
psql -h /var/run/postgresql -U successbrian -d people_unified -tA -c "
  SELECT COUNT(*) FROM people.people p
  JOIN people.pipelines pl ON p.id = pl.person_id
  WHERE pl.pipeline = 'oliabo_nashville'
    AND p.state = 'CA'
    AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford');
"

# Check recent web leads
psql -h /var/run/postgresql -U successbrian -d people_unified -tA -c "
  SELECT p.first_name, p.last_name, p.source, p.extra_data->>'source_detail' as source_detail
  FROM people.people p
  WHERE p.source = 'nashville_search'
    AND p.created_date >= NOW() - INTERVAL '1 day'
    AND p.state = 'CA'
  ORDER BY p.created_date DESC
  LIMIT 10;
```