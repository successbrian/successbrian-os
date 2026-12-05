# Atlanta NPI Complete Run — Jul 5, 2026

## Scale

- **696 API calls** to `https://npiregistry.cms.hhs.gov/api/`
- **12 taxonomy types** × **56 Atlanta metro cities**
- **13,279 raw results** → **11,573 unique providers** (deduped by NPI)
- **10,421 with phone numbers** (90%)
- **5,793 inserted** into `people_unified.people` + `people.pipelines`

## Taxonomy Breakdown (Top 20)

| Taxonomy | Count |
|---|---|
| Physical Therapist | 1,497 |
| Nurse Practitioner, Family | 1,091 |
| Social Worker, Clinical | 1,075 |
| Occupational Therapist | 1,036 |
| Chiropractor | 993 |
| Physician Assistant | 993 |
| Massage Therapist | 660 |
| Dietitian, Registered | 591 |
| Social Worker | 442 |
| Nurse Practitioner | 346 |
| Psychologist, Clinical | 332 |
| Physician Assistant, Medical | 321 |
| Psychologist | 246 |
| Acupuncturist | 187 |
| Physician Assistant, Surgical | 134 |
| Nurse Practitioner, Pediatrics | 126 |
| Registered Nurse | 94 |
| Midwife | 88 |
| Physical Therapist, Orthopedic | 67 |
| Physical Therapist, Pediatrics | 59 |
| Nutritionist | 55 |
| Nutritionist, Nutrition, Education | 48 |

## Insertion Details

- **Batch size:** 200 per VALUES chunk
- **Total batches:** 28 (5,793 high-value + medium-value leads)
- **Total time:** ~3 minutes for API calls + ~90 seconds for inserts
- **Errors:** 0
- **Pipeline entries created:** 5,793 (separate INSERT into `people.pipelines`)

## Schema Mapping

| NPI Field | people.people Column | Notes |
|---|---|---|
| `basic.first_name` | `first_name` | `.title()` applied |
| `basic.last_name` | `last_name` | `.title()` applied |
| `addresses[0].city` | `city` | `.title()` applied |
| — | `state` | Hardcoded 'GA' |
| `taxonomies[0].desc` | `occupation` | May be None — must use `(tax or "")` |
| `addresses[0].telephone_number` | `whatsapp` | No `phone` column exists |
| — | `source` | `'npi_atlanta'` |
| — | `lead_score` | 65 for all wellness-relevant providers |
| `number` | `extra_data` (jsonb) | `json.dumps({"npi": npi, "taxonomy": tax})` |

## Scripts Created

- `~/.hermes/scripts/atlanta-npi-scrape.py` — The scraper (696 API calls)
- `~/.hermes/scripts/atlanta-npi-insert.py` — The batch inserter (5,793 rows)

## Exhaustion Status

All 56 cities × 12 taxonomy types have been scraped. The NPI API for Atlanta metro is **fully exhausted**. Future cycles should:

1. **MSV/email enrichment** of the 10,421 phone-number leads
2. **Target chiropractors, massage therapists, dietitians** for highest Oliabo affinity
3. Do NOT re-scrape NPI for Atlanta — the API returns the same providers
