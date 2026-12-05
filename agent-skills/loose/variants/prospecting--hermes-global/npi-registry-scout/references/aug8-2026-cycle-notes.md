# Aug 8, 2026 — Nashville Fresno Cycle Notes

## Cycle Result: 61 New Leads Inserted

### Pipeline State Before
- Total `oliabo_nashville` pipeline: 7,848
- Fresno metro 6-city count: 7,376
- All leads from source `nashville_search`
- Wellness/MLM leads: 174

### NPI Discovery Execution
- Cities queried: fresno, clovis, madera, visalia, tulare, hanford
- Taxonomies: chiropractor, nutritionist, dietitian, massage therapist, acupuncturist, physical therapist, occupational therapist, nurse practitioner, registered nurse, dentist, pharmacist, psychologist, social worker, midwife, optometrist, physician
- Total providers checked: 3,158
- New candidates after dedup: 61
- Successfully inserted: 61

### Extended City Filtering
The NPI API `city` parameter is strict. Queries for `city=fresno` returned providers practicing in nearby towns. Filtering by LOCATION address against extended whitelist was required:

- Porterville, Corcoran, Chowchilla, Orange Cove, Lemoore, Coalinga, Sanger, Exeter, Dinuba, Woodlake, Kerman, Lindsay, Parlier, Fowler, Kingsburg, Selma, Farmersville

### Source Distribution (Inserted)
- Tulare: 29 dentists
- Visalia: 104 total new
- Fresno: 193 total new
- Madera: 56 total new
- Clovis: 50 total new
- Hanford: 29 total new

### Pipeline State After
- Total pipeline: 7,909 (+61)
- Fresno metro 6-city count: 7,422 (+46 in primary 6 cities)

### Technical Notes
- `urllib.request.urlopen` failed against NPI API — must use `curl` via subprocess
- ALL CAPS names normalized to title case
- `address_purpose == 'LOCATION'` used for city filtering
- `telephone_number` field in LOCATION address (not `telephone`)
- Batch insert with in-memory dedup avoided per-row DB round-trips
- Pipeline trigger requires `status='suspect'` for new pipeline entries
- Massage therapist queries returned empty for some cities — skipped silently

### A2A Hub
- Re-registered `oliabo-nashville`
- Heartbeat: active
- Messages found: 0
- Reports sent to: altair (queue), meghan-alpha (queue)
