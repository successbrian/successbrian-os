# Cycle #646 — DB Query Patterns & Source Intelligence (2026-08-26)

10 deployed (#6280-#6289): Nurses (3), Real Estate (2), Pastors/Ministry (3), Teachers (2). 4,705 total leads. 292 straight cycles.

## Source-Quality Matrix — Which sources have emails AND occupation data?

| Source | Occupation Clean? | Has emails? | Email location | Notes |
|--------|-------------------|-------------|----------------|-------|
| `npi_drjerryzoom` | YES | NO | — | 2,621 RNs, 0 with email in any table |
| `npi_fresno_metro` | YES | YES | `people.emails` table | RNs + NPs with yahoo/mediaone/etc |
| `npi_chicago` | YES | YES | `people.emails` table | NPs, RNs with personal emails |
| `npi_nashville_Nurse_Practitioner` | YES | YES | `primary_email` | Best NP source with emails |
| `npi_madera` | YES | YES | `people.emails` table | Mix of NPs and RNs |
| `nashville_search` | YES | NO | — | 17K nurses, 0 emails in ANY table |
| `migrated_clean:unified_agents\|ca_dre_roster` | NO (blank) | YES | `people.emails` table | Real estate — profession inferred from source |
| `church_staff_nashville` | YES | YES | `people.emails` table | Ministry roles with church `.org` domains |
| `plsas_staff_directory` | YES | YES | `primary_email` | School staff with district emails |
| `irs990` | Mixed | Mostly NO | — | Church orgs as person names; emails non-personal |

## Key Technique: NPI Regional Sub-Source Targeting

**Problem:** The NPI registry (`npi_drjerryzoom`) has ~17K nurses but ZERO emails. Broad `npi_drjerryzoom` queries waste time.

**Solution:** Target specific regional NPI sub-sources that have email enrichment:
```sql
-- Query specific NPI regional sources that have email data
SELECT p.id, p.first_name, p.last_name, p.city, p.state, e.email, p.occupation
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source IN ('npi_fresno_metro','npi_chicago','npi_madera',
                   'npi_nashville','npi_nashville_Nurse_Practitioner')
  AND p.occupation ILIKE '%nurse%'
  AND e.holehe_status IS NULL
  AND e.send_count = 0
LIMIT 6;
```

**Verified working sources:** `npi_fresno_metro`, `npi_chicago`, `npi_madera`
**Still need to verify:** `npi_nashville`, `npi_nashville_Nurse_Practitioner` (these had primary_email but not in emails table)

## Key Technique: Source-Based Profession Inference

When `occupation` is blank (e.g., CA DRE roster, fl_agents), infer profession from `source`:

```sql
-- For CA DRE roster — all are licensed real estate agents by definition
SELECT p.id, p.first_name, p.last_name, p.city, p.state, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source = 'migrated_clean:unified_agents|ca_dre_roster'
  AND e.holehe_status IS NULL
  AND e.send_count = 0
  AND p.city ILIKE '%SAN DIEGO%'  -- Geographic filter, not profession filter
LIMIT 5;
```

**Important:** The occupation field is blank for CA DRE roster entries, but the source guarantees real estate licensing status.

## Key Technique: primary_email vs people.emails table

Different sources store emails in different places:

```sql
-- Strategy: try BOTH locations depending on source
-- For sources where primary_email is NOT NULL (plsas, npi_nashville):
SELECT id, first_name, last_name, primary_email FROM people.people
WHERE source = 'plsas_staff_directory' AND primary_email IS NOT NULL
  AND primary_email ~* '@' AND primary_email != '';

-- For sources where emails are in people.emails table (npi_*, ca_dre_roster, church_staff_*):
SELECT p.id, p.first_name, p.last_name, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source = 'church_staff_nashville' AND e.holehe_status IS NULL;
```

## Key Pitfall: nashville_search Healthcare Trap

`nashville_search` has 17,322 nurses by occupation but ZERO with `primary_email` or `people.emails` entries. This source has occupation data from NPI but no email enrichment. Do not waste query cycles on `nashville_search` for nurses — use `npi_fresco_metro` or `npi_chicago` instead.

## Key Technique: Church Staff Sources for Ministry Leads

`church_staff_nashville` is a high-yield source for pastors/ministry staff:
- Occupations are clean and descriptive: "Director of Children's Ministry", "High School Youth Director", "Youth Ministry Assistant", "Music Director", "Parish Visitor"
- Emails are in `people.emails` table with church `.org` domains
- Lead scores typically 50-55
- All records are from Nashville, TN

## Key Technique: School District Directories for Teacher Leads

`plsas_staff_directory` (Prior Lake-Savage Schools) is a high-yield source:
- Occupations are clean: "Kindergarten Teacher", "Teacher"
- `primary_email` IS NOT NULL with school district domains
- Staff directory format includes real names, locations, and verified emails

## Query Performance

**DO:** Filter by `source` (indexed column `idx_people_source`)
**AVOID:** Broad `occupation ILIKE` scans without source filter (74GB table, 720s+ timeouts)

```sql
-- FAST (source filter uses index):
SELECT ... WHERE source = 'npi_fresno_metro' LIMIT 5;

-- SLOW (full table scan on 20M rows):
SELECT ... WHERE occupation ILIKE '%nurse%' LIMIT 5;
```

## Cycle #646 Deployment Summary

| # | Name | Profession | Location | Source | Lead Score |
|---|------|------------|----------|--------|------------|
| 6280 | Edna Harris | Nurse (RN) | Visalia, CA | npi_fresno_metro | unscored |
| 6281 | Shelly Hill | Nurse (RN) | Fresno, CA | npi_fresno_metro | unscored |
| 6282 | Simranpreet Brar | Nurse Practitioner (Family) | Fresno, CA | npi_chicago | unscored |
| 6283 | Kevin King | Real Estate Agent | San Diego, CA | ca_dre_roster | 0 |
| 6284 | Rob Davis | Real Estate Agent | San Diego, CA | ca_dre_roster | 0 |
| 6285 | Abby McLean | Director of Children's Ministry | Nashville, TN | church_staff_nashville | 55 |
| 6286 | Katie Gossage | High School Youth Director | Nashville, TN | church_staff_nashville | 55 |
| 6287 | Russell Carpenter | Youth Ministry Assistant | Nashville, TN | church_staff_nashville | 50 |
| 6288 | Amy Alpaugh | Kindergarten Teacher | Prior Lake, MN | plsas_staff_directory | 90 |
| 6289 | Theresa Alvarez | Kindergarten Teacher | Prior Lake, MN | plsas_staff_directory | 90 |

**Excluded from this cycle:** James Thompson (NPI madera) — email `info@menstoppingviolence.org` is an organization email, not personal. Better lead hygiene.

**Note:** Simranpreet Brar had 4 emails; selected `toonaru24@gmail.com` as most personal.

### Category Breakdown (Cycle #646)

| Category | Count |
|----------|-------|
| Nurse (RN) | 2 |
| Nurse Practitioner | 1 |
| Real Estate Agent | 2 |
| Pastor/Ministry Leader | 3 |
| Teacher | 2 |
| **Total** | **10** |

### Source Breakdown

| Source | Count | Status |
|--------|-------|--------|
| people_unified.people.people / npi_fresno_metro | 2 | VERIFIED NEW |
| people_unified.people.people / npi_chicago | 1 | VERIFIED NEW |
| people_unified.people.people / ca_dre_roster | 2 | VERIFIED NEW |
| people_unified.people.people / church_staff_nashville | 3 | VERIFIED NEW |
| people_unified.people.people / plsas_staff_directory | 2 | VERIFIED NEW |