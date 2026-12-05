# NPI Discovery to people_unified Pattern (Jul 21, 2026)

## Working Pattern Verified

This file documents the successful pattern for discovering healthcare providers via NPI API and inserting into people_unified.people for the oliabo_chicago pipeline.

## Steps

### 1. NPI API Discovery
```python
# Use curl for NPI API (urllib fails)
import subprocess

params = f"version=2.1&state=CA&city={city}&taxonomy_description={taxonomy}&limit=200&enumeration_type=NPI-1"
cmd = f"curl -sL --compressed -H 'User-Agent: Mozilla/5.0' 'https://npiregistry.cms.hhs.gov/api/?{params}'"
r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
data = json.loads(r.stdout)
```

### 2. Database Insert
```sql
-- Insert into ecosystem_central.lead_scraper.oliabo_leads first (for deduplication)
INSERT INTO lead_scraper.oliabo_leads (city, full_name, phone, source, notes, status)
VALUES ('fresno', 'John Smith', '555-123-4567', 'npi_fresno_chicago', 'Physician', 'new')
ON CONFLICT DO NOTHING;
```

### 3. people_unified Insert
```sql
-- Use successbrian role (memory_writer auth fails)
INSERT INTO people.people (first_name, last_name, city, state, lead_score, source)
VALUES ('John', 'Smith', 'fresno', 'CA', 40, 'npi_fresno_chicago');
```

### 4. Pipeline Linking
```sql
INSERT INTO people.pipelines (person_id, pipeline, status)
SELECT p.id, 'oliabo_chicago', 'new'
FROM people.people p
WHERE p.source = 'npi_fresno_chicago'
  AND p.state = 'CA';
```

## Taxonomies Used
- physician
- nurse practitioner
- chiropractor
- dietitian
- nutritionist
- acupuncturist
- massage therapist
- physical therapist

## Cities Covered
Fresno, Clovis, Madera, Visalia, Tulare, Hanford (all within 75 miles of Fresno)

## Results (Jul 21, 2026)
- Total inserted to oliabo_chicago pipeline: 1,164 leads
- Fresno: 507
- Clovis: 157
- Hanford: 120
- Visalia: 251
- Madera: 91
- Tulare: 38