# Cycle #608 Name-Match Reality Check

## Critical Pitfall: Raw Counts ≠ Deployable Leads

**What happened:** Cycles #605-#607 reported reserve pool counts of 108 dietitians, 83 optometrists, 5 PA-C based on raw `COUNT(*)` of records with `primary_email IS NOT NULL`. These counts include records where the email local-part does NOT match the person's name.

**The name-matching algorithm** (both first AND last name must appear in email local-part, split on `.`) is extremely restrictive. Actual deployable counts:
- Dietitians: 3 (not 108)
- Optometrists: 5 (not 83)
- PA-C: 1 (not 5)
- Chiropractors: 7 (not 113)
- Counselors/Social Workers: 8 (not 579)

## SQL Pattern for Accurate Counts

```sql
-- CORRECT: count only name-matched emails
SELECT COUNT(*) FROM people.people
WHERE source = 'fresno_search'
AND lower(occupation) LIKE '%dietitian%'
AND primary_email IS NOT NULL
AND primary_email != ''
AND lower(first_name) = ANY(string_to_array(lower(SPLIT_PART(primary_email, '@', 1)), '.'))
AND lower(last_name) = ANY(string_to_array(lower(SPLIT_PART(primary_email, '@', 1)), '.'))
AND lower(primary_email) NOT IN (<deployed_emails_list>)

-- WRONG: counts ALL email-bearing records
SELECT COUNT(*) FROM people.people
WHERE source = 'fresno_search'
AND lower(occupation) LIKE '%dietitian%'
AND primary_email IS NOT NULL
```

## Deployed Emails Dedup

Always extract deployed emails before querying:
```bash
grep -oP '\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b' \
  /home/successbrian/gotbackup-agent-output/leads-found.md | \
  sort -u > /tmp/deployed_emails.txt
```

Then exclude in SQL:
```sql
AND lower(primary_email) NOT IN (SELECT lower(email) FROM deployed_emails_temp)
```

## Fresh Reserve After Cycle #608

| Vein | Fresh (name-matched) | Status |
|------|---------------------|--------|
| Dietitians | 1 | ⚠️ Nearly exhausted |
| Optometrists | 0 | 🟡 EXHAUSTED |
| PA-C | 0 | 🟡 EXHAUSTED |
| Physical Therapists | 1 | Active |
| Chiropractors | 5 | Active |
| Counselors/Social Workers | 8 | NEW PRIMARY TARGET |
| Occupational Therapists | 2 | Active |
| Massage Therapists | 2 | Active |
| **Total** | **19** | ~2 more cycles |

## Exploration Results (Cycle #608)

Broader sources beyond fresno_search yielded:
- **Nurses:** 18 fresh name-matched (npi_nashville: 8, npi_madera: 3, npi_visalia: 3, npi_clovis: 2, fresno_search: 2)
- **Pastors/Clergy:** 17 fresh name-matched (edina50mi_searxng: 12, atlanta_search: 2, mn-statewide: 2)
- **Teachers:** 4 fresh (oliabo_edina_recruiter: 3, twincities_yoga_directory: 1)
- **Small Biz Owners:** 5 fresh (oliabo_edina: 4, linkedin: 1)
