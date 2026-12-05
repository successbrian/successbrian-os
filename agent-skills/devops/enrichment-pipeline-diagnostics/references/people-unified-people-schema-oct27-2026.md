# people_unified.people.people Schema Reality — Oct 27 2026

## The Live Active Table: people_unified.people.people

This is the ACTUAL enrichment target (211M+ rows), NOT `public.people_people` (47 rows, stale legacy).

### Schema
- **PK**: `id` (integer, serial)
- **Direct columns**: `id`, `first_name`, `last_name`, `source`, `sources` (text[]), `city`, `state`, `country`, `whatsapp`, `primary_email`, `lead_score`, `msv_date`, `msv_result`, `maigret_date`, `maigret_result`, `searxng_date`, `searxng_result`, `tags`, `deceased`, `birthdate`, `extra_data` (jsonb), `created_date`, `last_contact`, `mlm_companies`, `status`, `occupation`, `smoker`, `diabetic`, `weightloss`, `pain`, `interests`, `last_processed_by`, `enriched_at`, `relationship_to_deceased`, `vera_date`, `vera_result`, `enrichment_state`, `msv_source`, `msv_enriched_at`, `msv_confidence`, `campaign_tag`
- **NOT** `email` — column is `primary_email`
- **NOT** `created_at` — column is `created_date`
- **`enrichment_state`** CHECK constraint: `none | partial | full | msv_only | email_only`

### Separate Lookup Tables
- **`people.phones`**: `person_id` (FK), `phone`, `phone_type`, `last_tried`, `created_at`, `source`
- **`people.addresses`**: `person_id` (FK), `street`, `city`, `state`, `zip`, `country`, `address_type`, `created_at`
- **`people.emails`**: `person_id` (FK), `email`, `email_type`, `holehe_status`, `source`, `created_at`, `validation_status`, `send_order`, `cadence_state`, etc.
- **`people.social_profiles`**: person_id FK, social handles

### extra_data jsonb Fields
Structured fields populated by Muse/braintrust agents:
- `support_email` — contact email (extractable as free enrichment vector)
- `website` — company/personal website
- `notes` — detailed context, vetting notes
- `classification` — Brian's classification rules
- `desk` — which desk (e.g., "TradesDesk")
- `logged` — date added
- `not_mlm` — boolean
- `logged_by` — agent name (e.g., "Muse")
- `correction` — Brian corrections
- `relationship` — Brian's relationship note
- `company_database` — people.companies id

### Query Patterns
```sql
-- People needing enrichment (24h)
SELECT id, first_name, last_name, source, primary_email, occupation, enrichment_state
FROM people.people
WHERE created_date > now() - interval '24 hours'
  AND (primary_email IS NULL OR occupation IS NULL);

-- Extract support_email from extra_data
SELECT id, first_name, last_name, extra_data->>'support_email' as support_email
FROM people.people
WHERE extra_data ? 'support_email'
  AND (primary_email IS NULL OR primary_email = '');

-- Enrichment state distribution (24h)
SELECT enrichment_state, COUNT(*)
FROM people.people
WHERE created_date > now() - interval '24 hours'
GROUP BY 1;
```

### Enrichment Technique: extra_data Extraction
When V4Pro unavailable AND Holehe/Thatsthem blocked:
1. Query records where `extra_data ? 'support_email'` AND `primary_email IS NULL`
2. Insert `extra_data->>'support_email'` into `people.emails` table
3. Update `people.people.primary_email` from the extracted email
4. Update `enrichment_state` to `email_only`
5. Verify with quality gate

### Known Blockers (Oct 27)
- `msv_task_queue` exists in `people_unified` but `successbrian` user has permission denied
- `holehe_results` table does NOT exist in `people_unified`
- V4Pro balance -$0.07 (unavailable for enrichment reasoning)
- 1.5M+ stale records need enrichment (records >24h old with state=none)

### Sources
- Live psql queries on people_unified.people.people, Oct 27 2026
- Jerry Norton enrichment test (ID 290862146, muse-research)
- Schema verification via `\\d people.people`