# Got Backup Lead Collection Pattern - Cycle 729

## Sources and Offsets Used

| Source | Purpose | Limit | Offset |
|--------|---------|-------|--------|
| unified_agents|ca_dre_roster | Real Estate Agents (CA DRE) | 3 | 10 |
| npi_fresno_metro | Health Educators | 2 | 20 |
| chicago_search | School Counselors | 2 | 15 |
| cslb_contractors | Licensed Contractors | 3 | 15 |

## Query Pattern

Each source queried with:
```sql
SELECT id, first_name, last_name, occupation, city, state, primary_email, source
FROM people.people
WHERE source = '<source>'
  AND first_name IS NOT NULL
  AND last_name IS NOT NULL
  AND first_name != last_name
  AND <occupation_filter>
  AND primary_email IS NOT NULL
  AND primary_email != ''
ORDER BY id DESC
LIMIT <limit> OFFSET <offset>;
```

Occupation filters:
- unified_agents|ca_dre_roster: (implicitly all, as we want all agents)
- npi_fresno_metro: (occupation ILIKE '%nurse%' OR occupation ILIKE '%practitioner%' OR occupation ILIKE '%health%' OR occupation ILIKE '%medical%' OR occupation ILIKE '%counsel%' OR occupation ILIKE '%therapist%' OR occupation ILIKE '%clinician%')
- chicago_search: (occupation ILIKE '%teacher%' OR occupation ILIKE '%educator%' OR occupation ILIKE '%school%' OR occupation ILIKE '%counsel%' OR occupation ILIKE '%social worker%' OR occupation ILIKE '%health%' OR occupation ILIKE '%nurse%' OR occupation ILIKE '%principal%' OR occupation ILIKE '%admin%')
- cslb_contractors: (primary_email IS NOT NULL AND primary_email != '')  # all contractors with email

## Dedup

- Intra-batch dedup by (db_id, name)
- Cross-batch dedup handled by the apply script (checking against leads-found.md)

## Output

Produces cycle729_output.json with 10 prospects, each containing:
- db_id, first_name, last_name, name (uppercase), profession, location, fit, source, email

## Verification

A verification script (scripts/verify_gotbackup_leads.py) checks:
1. leads-found.md header contains correct cycle number and total leads
2. JSON file is valid and contains 10 prospects with required fields
3. Expected names are present

Run verification after apply step to ensure correctness.