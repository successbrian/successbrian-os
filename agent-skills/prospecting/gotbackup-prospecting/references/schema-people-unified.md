# people_unified.people.people — Schema Reference

Full column listing as of 2026-08-11:

| Column | Type | Notes |
|--------|------|-------|
| id | integer | Primary key. Higher IDs are newer (231xxxxxx-235xxxxxx range = wellness leads). |
| first_name | text | May be empty for business-name entries (e.g., "Orano Chiropractic"). |
| last_name | text | May be empty. |
| source | text | Origin of the lead. See source quality guide below. |
| sources | ARRAY | Multiple source tags. |
| city | text | City name. |
| state | text | 2-letter state code. |
| country | text | Country code. |
| whatsapp | text | Rarely populated. |
| primary_email | text | **The email column.** WARNING: `six_state_hourly` and `nashville_search` sources put PHONE NUMBERS here. |
| lead_score | smallint | 0-100 score. |
| msv_date | timestamp | MSV enrichment date. |
| msv_result | text | MSV enrichment result. |
| maigret_date | timestamp | Maigret username search date. |
| maigret_result | text | Maigret result. |
| searxng_date | timestamp | SearXNG search date. |
| searxng_result | text | SearXNG result. |
| tags | ARRAY | Mostly `{oliabo, edina_prospect}` — NOT useful for profession filtering. |
| deceased | boolean | Deceased flag. |
| birthdate | date | DOB. |
| extra_data | jsonb | Rich field. May contain: msv_phones, msv_addresses, msv_relatives, business name, phone, address, specialties, source_url, enrichment metadata. |
| created_date | timestamp | Row creation date. |
| last_contact | timestamp | Last contact date. |
| mlm_companies | ARRAY | MLM company affiliations. |
| status | text | Status field. |
| occupation | text | **The profession column.** Use `ILIKE` for filtering. Case-sensitive! "Chiropractor" ≠ "chiropractor". Always use `ILIKE`. |
| smoker | boolean | Smoker flag. |
| diabetic | boolean | Diabetic flag. |
| weightloss | boolean | Weight loss interest. |
| pain | boolean | Pain interest. |
| interests | ARRAY | Interest tags. |
| last_processed_by | text | Which agent last processed. |
| enriched_at | timestamptz | Enrichment timestamp. |
| relationship_to_deceased | text | Obituary relationship. |

## Source Quality Guide

| Source | Email Quality | Notes |
|--------|--------------|-------|
| oliabo_edina_recruiter | ⭐⭐⭐⭐⭐ BEST | Real personal/branded emails. Dietitians, acupuncturists, psychologists, wellness pros. |
| oliabo_edina_scout | ⭐⭐⭐⭐⭐ | Real emails. Massage therapists, wellness owners. |
| oliabo_edina_search | ⭐⭐⭐⭐ | Real emails. Chiropractors, massage therapists. |
| web_search_direct | ⭐⭐⭐⭐ | Real emails. Chiropractors. |
| rightfit_directory | ⭐⭐⭐⭐ | Real emails. Personal trainers in Minnetonka area. |
| web_search_healthprofs | ⭐⭐⭐⭐ | Real emails. Dietitians/nutritionists. |
| oliabo_edina_sync | ⭐⭐⭐ | Real emails. Mixed wellness. |
| prospect-research | ⭐⭐⭐ | Real emails. Mixed professions. |
| six_state_hourly | ⭐⭐ MIXED | Some real emails (chiropractors, acupuncturists) but MANY phone numbers. Filter: `primary_email ~ '@'`. |
| daily_six_state | ⭐⭐⭐ | Real emails. Cross-state dietitians, yoga teachers. |
| nashville_search | ❌ USELESS | Phone numbers as primary_email. Nurses, PTs, OTs — all phone-only. |
| npi_* (any NPI source) | ❌ USELESS | Zero emails. Dentists, chiropractors, PTs from NPI database. |
| fec_donor* | ⭐ | Mostly junk emails (zoominternet.net, myfam.com, etc.). Very old data. |
| fresno_search | ⭐ | Personal emails but California-only dentists. |

## Query Pattern (proven, fast)

```sql
SELECT id, first_name, last_name, occupation, primary_email, city, state, source
FROM people.people
WHERE primary_email IS NOT NULL 
  AND primary_email != ''
  AND primary_email ~ '@'   -- FILTER OUT PHONE NUMBERS
  AND occupation ILIKE '%target_profession%'
  AND state IN ('MN', 'WI', 'IA')
  AND id NOT IN (list_of_already_used_ids)
ORDER BY id DESC
LIMIT 10;
```

Never use `SELECT *` — the `extra_data` jsonb column is huge and slows queries. Always select specific columns.
