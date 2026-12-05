# people_unified.people Column Schema — Verified Aug 8, 2026

## Verified Columns (Deduced from `information_schema`)

```sql
id, first_name, last_name, source, sources, city, state, country,
whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date,
maigret_result, searxng_date, searxng_result, tags, deceased, birthdate,
extra_data, created_date, last_contact, mlm_companies, status, occupation,
smoker, diabetic, weightloss, pain, interests, last_processed_by,
enriched_at, relationship_to_deceased
```

## Columns That Do NOT Exist

| Missing Column | Notes |
|----------------|-------|
| `primary_phone` | Phone must NOT be inserted here. The table has no phone column. |
| `notes` | Free-text notes are not supported. |
| `full_name` | Use `first_name` + `last_name` instead. |

## Insert Pattern (Working)

```sql
INSERT INTO people.people
  (first_name, last_name, source, city, state, lead_score, occupation, status)
VALUES ('Jane', 'Doe', 'nashville_search', 'fresno', 'CA', 40, 'chiropractor', 'suspect')
ON CONFLICT DO NOTHING;
```

## NPI-Specific Notes

- NPI `basic.first_name` / `basic.last_name` are often ALL CAPS. Convert to title case before insert.
- NPI provides `telephone_number` in `addresses[].telephone_number` when `address_purpose == 'LOCATION'`, but **do not insert it into `people.people`** — the table has no phone column.
- If phone retention is required for a cycle, store it in a separate table or in `extra_data` jsonb if available.
