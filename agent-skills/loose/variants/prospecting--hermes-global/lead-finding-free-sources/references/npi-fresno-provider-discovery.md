# NPI Fresno Metro Healthcare Provider Discovery (Jul 21, 2026)

## Working Pattern for Dream Big Fresno Event (Aug 15, 2026)

### Target Cities
Fresno, Clovis, Madera, Visalia, Tulare, Hanford - all within 75-mile radius of Fresno, CA

### API Call Pattern
```python
# Use curl, NOT urllib (urllib returns empty responses from NPI API)
cmd = f"curl -sL --compressed 'https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city={city}&taxonomy_description={taxonomy}&limit=200&skip=0'"
r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
```

### Database Insert
```sql
-- people_unified.people schema (first_name/last_name, NOT full_name)
INSERT INTO people.people (first_name, last_name, city, state, lead_score, source)
VALUES ('John', 'Smith', 'fresno', 'CA', 40, 'npi_fresno_chicago');
```

### Pipeline Linking
```sql
INSERT INTO people.pipelines (person_id, pipeline, status)
SELECT p.id, 'oliabo_chicago', 'new'
FROM people.people p
WHERE p.source = 'npi_fresno_chicago';
```

### Results
- Total Fresno metro: 1,164 healthcare providers
- Fresno: 507
- Clovis: 157
- Hanford: 120
- Visalia: 251
- Madera: 91
- Tulare: 38