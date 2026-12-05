# Enrichment Schema Reference (2026-11-06)

## public.people_people (ecosystem_central) — 36 records

```
person_id: uuid
organization_id: uuid
first_name: varchar
last_name: varchar
handle_or_nickname: varchar
email: varchar
phone: varchar
is_primary_contact: boolean
notes: text
created_at: timestamptz
occupation: text
```

No `id`, `name`, `city`, `state`, `enrichment_state`, or `last_enriched` columns. Use `person_id` (UUID), not `id` (integer). No `id_seq` for currval — query `SELECT MAX(person_id)` instead.

## successbrian_os.email_people_candidates — 752 records

```
id: integer
message_key: text
candidate_type: text
person_name: text
company_name: text
email_addr: text
domain: text
evidence_subject: text
status: text
extraction: jsonb
created_at: timestamptz
```

No `enriched` column. Status values may be 'pending'/'processed' etc. — query first.

## successbrian_os.enrichment_throughput_history

```
id: integer
checked_at: timestamptz (NOT inserted_at!)
records_enriched: integer
emails_added: integer
phones_added: integer
addresses_canonicalized: integer
quality_pass_rate: numeric
missing_email: integer
missing_phone: integer
missing_address: integer
missing_occupation: integer
queue_depth: integer
blockers: text
source: text
```

## people_unified.people.people — 211M rows

```
id: integer
first_name: text, last_name: text
source: text, sources: ARRAY
city: text, state: text
primary_email: text
occupation: text
whatsapp: text
enrichment_state: text
msv_result: text, msv_date: timestamp
maigret_result: text, maigret_date: timestamp
searxng_result: text, searxng_date: timestamp
vera_result: text, vera_date: timestamp
extra_data: jsonb
enriched_at: timestamptz
```

No separate phone/address tables in people_unified (they exist in the `people` schema but are not usable for enrichment writes).

## CRITICAL: execute_code pitfalls

1. **F-strings with backslashes crash** — use string concatenation: `print("id=" + str(result[0]))` not f-string with escaped quotes
2. **Pass datetime as parameter, not SQL `now()`** — `cur.execute("INSERT ... VALUES (%s)", (now,))` not `VALUES (now)`
3. **cur.execute() returns None for INSERT** — don't chain .fetchone() to an INSERT
4. **schema.prefix required** — `people.people` needs `people_unified.people.people`, `public.people_people` needs `ecosystem_central.public.people_people`
