# Cycle #507 -- Realtor + Nurse DB tracks: schema facts + quality gates

Deployed 10 (#4890-#4899): 5 realtors (CA/AZ/FL/CO/NV) + 5 Fresno NPs. 3,305 -> 3,315. 151 straight cycles.

## Personal-email LOCAL-PART match gate (the missing quality filter)

The `primary_email ~ '@(gmail|yahoo|hotmail|outlook|aol|icloud|live|msn|comcast|att|sbcglobal|verizon|cox|earthlink|ymail|rocketmail|prodigy)\.'` filter removes catch-alls, but does NOT remove emails whose local-part belongs to a DIFFERENT person or a business. Before deploying any personal-email lead, eyeball the local-part against the name:

- **REJECT** if the local-part is another person's first name (spouse/family): `russell.bennett@` (Christine Bennett), `donald.cooley@` (Sheri Cooley), `kathysprs1@` (Charles Andrews), `moolah_mike@` (Larissa Anderson), `cityautobody49417@` (Laura Anderson), `bridgitsurveys@` (Jarvis Anderson), `dick.burkhart@` (Adam Burkhart).
- **REJECT** business/catch-all-in-disguise: `privacenotice@`, `transamerica1@`, `info@`/`noreply@`.
- **REJECT** inappropriate/unprofessional local-parts: `sexymixmama1185@` (Dominique Anderson).
- **REJECT** cross-state contamination: an AZ-track row with `city` in MN/TN (e.g. "ARSEN AMINOV | BLOOMINGTON, MN" inside `AZ ADRE Individual Licensee`).
- **ACCEPT** if the local-part matches the name OR is a plausible neutral personal handle (initials+name, shortened given name, name+digits, maiden name): `zeinaaara512@`, `robertaussprung@`, `taylorallen@`, `amorimkeith1@`, `ctabbott07@`, `kimberely.durham@`, `m.delossantos51285@`, `jenniferdelayo@`, `cynthia.felix@`, `ramandipkaur@`.

This gate rejected ~30 candidates in #507. It is the difference between "has a personal-domain email" and "email that plausibly belongs to THIS person."

## Dedup: BOTH email AND name (fresno_search has multi-email rows per person)

`fresno_search` can hold MULTIPLE rows for the same person with DIFFERENT emails ("Dennis Allison" deployed as `shayla.allison@hotmail.com` but also holds `denlo73@comcast.net`; "Lisa Chapa" holds `red19star@` AND `joelsa37@`). Email-only dedup lets name-variant duplicates through. Verify each candidate BOTH ways against deployed lines:

- email: `grep -cF "$email" leads-found.md`
- name: regex `^\| [0-9]+ \| \*\*<name>\*\*`

#507 caught 5 already-deployed names (Combs #4867, Allenger #4846, Andrew #4855, Asrat #4848, Bath #4866) that a specific-specialty query returned as "fresh" because that query did NOT apply the deployed-email filter. **Lesson: apply the deployed-email filter INSIDE every candidate query -- a second query that skips the filter reintroduces deployed names.**

## people.people schema (confirmed #507)

No `phone` column. Full column list: id, first_name, last_name, source, sources[], city, state, country, whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags[], deceased, birthdate, extra_data (jsonb), created_date, last_contact, mlm_companies[], status, occupation, smoker, diabetic, weightloss, pain, interests[], last_processed_by, enriched_at, relationship_to_deceased.

Realtor `occupation` is NULL/empty -- derive profession from `source`.

## Track source values (exact, confirmed #507)

| Track | source value (verified subset) | state |
|-------|-------------------------------|-------|
| CA realtors | `unified_agents|ca_dre_roster` (~483K) | CA |
| AZ realtors | `unified_agents|AZ ADRE Individual Licensee` (~67K) | AZ |
| FL realtors | `unified_agents|fl_dbpr` (~344K) | FL |
| CO realtors | `unified_agents|co_dora_roster` (~52K) | CO |
| NV realtors | `unified_agents|nv_red_roster` (~31K) | NV |
| NY realtors | `unified_agents|ny_socrata_roster` (~132K, UNTAPPED) | NY |
| Fresno nurses | `fresno_search` (filter `occupation ILIKE '%nurse%'`) | CA |

`migrated_clean:unified_agents|<track>` = raw roster (10-25x larger, mostly no usable email). Ignore for prospecting.

Nurse specialty diversity: `fresno_search` occupation holds specific values (`Nurse Practitioner, Obstetrics & Gynecology`, `Nurse Practitioner, Pediatrics`, `Nurse Practitioner, Family`, `Nurse Practitioner, Critical Care Medicine`, `Nurse Anesthetist, Certified Registered`, `Registered Nurse, Wound Care`). Filter `occupation ILIKE '%nurse%' AND occupation !~* '^nurse practitioner$'` to surface the specific-specialty rows; the generic `nurse practitioner` rows are the common bulk.
