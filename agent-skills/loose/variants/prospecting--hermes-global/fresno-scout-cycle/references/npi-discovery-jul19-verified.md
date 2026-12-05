# NPI Registry Fresno Metro Discovery (Jul 19, 2026)

## Pattern Used
Successfully queried NPI Registry API for Fresno metro healthcare providers.

## Cities Covered
- Fresno, Clovis, Madera, Visalia, Tulare, Hanford

## Taxonomies Queried
- physician, nurse practitioner, massage therapist, acupuncturist
- dietitian, pharmacist, optometrist, psychologist, physical therapist
- chiropractor, nutritionist, dentist, occupational therapist
- social worker, midwife, licensed practical nurse, registered nurse

## Results
- **Total providers found:** 3,465
- **Insert rate:** 100% new records (no duplicates detected in first pass)
- **API response:** Clean JSON, no rate limiting observed
- **Cities covered:** All 6 Fresno metro cities yielded results

## Working curl command
```bash
curl -sL --compressed -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" \
  "https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=physician&limit=200&enumeration_type=NPI-1"
```

## SQL Insert Pattern
```sql
INSERT INTO lead_scraper.oliabo_leads (city, full_name, email, phone, source, notes, status, quality_score)
VALUES ('Fresno', 'First Last', '', '', 'npi_fresno_metro', 'NPI: physician', 'new', 40)
ON CONFLICT DO NOTHING;
```

## Rate Limiting
- 0.2-0.3s delay between queries sufficient
- No authentication required
- Max 200 results per query