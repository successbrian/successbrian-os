# Cycle #504 -- Realtor + Nurse DB Track Query Patterns (PROVEN)

Deployed 10 leads (#4860-#4869): 5 licensed realtors (CA/CO/FL/NV) + 5 Fresno nurses.

## Exact source strings (NOT array elements, NOT 'unified_agents')

The `source` column is a PIPE-DELIMITED string, e.g. `unified_agents|ca_dre_roster`.
The `sources` array also exists but is a single element holding the same pipe-joined
string. Match on `source = 'unified_agents|<track>'` EXACTLY.

| Track | source value | Profession | State |
|-------|-------------|-----------|-------|
| CA realtors | `unified_agents\|ca_dre_roster` | Real Estate Agent | CA |
| CO licensees | `unified_agents\|co_dora_roster` | Real Estate Agent | CO |
| FL licensees | `unified_agents\|fl_dbpr` | Real Estate Agent | FL |
| NV licensees | `unified_agents\|nv_red_roster` | Real Estate Agent | NV |
| AZ licensees | `unified_agents\|az_adre` | Real Estate Agent | AZ |
| Fresno nurses | `fresno_search` | NP/RN (filter occupation) | CA |

## Critical gotchas

1. **`occupation` is NULL on ALL realtor rows.** Do NOT filter realtor queries on
   occupation -- the profession ("Real Estate Agent") is DERIVED from the source track.
   Use: `source = 'unified_agents|ca_dre_roster'` AND primary_email filter, no occupation clause.

2. **`fresno_search` is MIXED healthcare, not nurses-only.** It holds chiropractors
   (214+), pharmacists (1,024+), social workers (815), dentists (622), physicians,
   psychologists, PTs, optometrists, dietitians, AND nurses. To get nurses add:
   `AND occupation ILIKE '%nurse%'` (catches "nurse practitioner", "Nurse Practitioner,
   Family", "Registered Nurse", etc.). #503's note calling fresno_search "NPs" was imprecise.

3. **`npi_fresno_metro` is PHONE-ONLY.** primary_email holds phone numbers (e.g.
   `559-435-7546`). Useless for Got Backup. Do NOT query for emails. It's the NPI mirror
   of fresno_search (same people, no emails).

4. **`migrated_clean:unified_agents|<track>` is a SECOND variant** (1.23M rows for CA).
   These rows have EMPTY primary_email -- the email lives in `people.emails` (person_id
   join). Skip for now; the non-migrated `unified_agents|<track>` rows have primary_email
   populated directly.

## Proven query (realtors)

```sql
SELECT id, first_name, last_name, primary_email, city, state
FROM people.people
WHERE source = 'unified_agents|ca_dre_roster'
  AND primary_email ~ '@(gmail|yahoo|hotmail|outlook|live|aol|icloud|msn|comcast|att|sbcglobal|bellsouth|cox|verizon|earthlink|juno|netzero|prodigy|mac)\.'
  AND first_name IS NOT NULL AND first_name <> ''
  AND last_name IS NOT NULL AND last_name <> ''
  AND (deceased IS NULL OR deceased = false)
ORDER BY id LIMIT 60;
```

## Proven query (nurses)

```sql
SELECT id, first_name, last_name, occupation, primary_email, city, state
FROM people.people
WHERE source = 'fresno_search'
  AND occupation ILIKE '%nurse%'
  AND primary_email ~ '@(gmail|yahoo|hotmail|outlook|live|aol|icloud|msn|comcast|att|sbcglobal|bellsouth|cox|verizon|earthlink|juno|netzero|prodigy|mac)\.'
  AND first_name IS NOT NULL AND first_name <> ''
  AND last_name IS NOT NULL AND last_name <> ''
  AND (deceased IS NULL OR deceased = false)
ORDER BY id LIMIT 120;
```

## Dedup

Extract ALL deployed emails once: `grep -oE '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' leads-found.md | sort -u`.
Then skip any candidate whose (lowercased) email is in that set. Also grep full name
and last name as a belt-and-suspenders check (name could be deployed under a different
email after a rebrand).

## Name case

Some roster rows are ALL-CAPS (`AMBER VASQUEZ`, `John BASSI`). Title-case first/last
before writing the entry. Prefer name-matched email local-parts (score the local-part
against first/last) over joke/numeric-heavy locals.
