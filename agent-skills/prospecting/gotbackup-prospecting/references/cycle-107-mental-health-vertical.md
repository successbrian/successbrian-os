# Cycle #107 Mental Health Vertical Discovery

Date: 2026-08-07 | Cycle: #107 | Deployed: #1117–#1126

## Discovery: Mental Health Practitioners in Chiropractor+Wellness Query

**Unexpected discovery:** The chiropractor+wellness OFFSET 60 query returned 5 licensed mental health professionals alongside 2 chiropractors. These practitioners have tags like `psychologist`, `therapist`, `counselor`, `gestalt` — all under the `wellness` umbrella that the intersection query catches.

This was NOT predicted. The mental health vertical emerged organically from the broadening chiropractor search.

## Deployed Mental Health Practitioners (#107)

| # | Name | License | Location | Email | Tags |
|---|------|---------|----------|-------|------|
| 1121 | Juliann Miller | Psychologist | Edina, MN | juliann@juliannmiller.com | psychologist, wellness, mental-health |
| 1122 | Kat Ludwig | LMFT | St Louis Park, MN | katludwigcounseling@gmail.com | therapist, wellness |
| 1123 | Cate Zinkel | LPC | Edina, MN | flourishcounselingmn@gmail.com | therapist, counselor, wellness |
| 1124 | Barbara Stamp | Gestalt Therapist | Edina, MN | bestamp7@outlook.com | therapist, wellness, gestalt |
| 1125 | Deb Hennen-Bergman | Psychotherapist + Yoga | Bloomington, MN | deb@innerpeace-therapy.com | yoga, psychotherapist, meditation |

## Why Mental Health Pros Fit Got Backup

**All are HIPAA-governed solo practitioners.** Each manages:
- Therapy session notes (SOAP/DAP format) — irreplaceable clinical IP
- Psychological assessments and diagnostic evaluations
- Treatment plans and progress documentation
- Intake forms with protected health information (PHI)
- State licensing board ethics requirements explicitly mandate data protection

**Zero institutional IT support.** Solo private practice = personal laptop is the entire clinical infrastructure. One hard drive failure destroys years of clinical records.

**Recurring revenue model alignment.** Private practice therapists already understand recurring client relationships — Got Backup's subscription model is a natural fit.

## Query Origin

These 5 practitioners came from the standard chiropractor+wellness tag intersection query with OFFSET 60:

```sql
SELECT id, first_name, last_name, primary_email, city, state, occupation, lead_score, tags
FROM people.people 
WHERE primary_email IS NOT NULL
  AND deceased IS NOT TRUE
  AND tags && ARRAY['chiropractor','wellness']::text[]
  AND first_name IS NOT NULL AND first_name != '' AND last_name IS NOT NULL AND last_name != ''
ORDER BY created_date DESC
OFFSET 60 LIMIT 20;
```

The wellness tag umbrella captured them — they share no chiropractor tags, only wellness-adjacent tags (psychologist, therapist, etc.).

## Pool Depth Assessment

**Unknown but promising.** The 5 mental health practitioners were a SIDE EFFECT of the chiropractor query — not a targeted search. This suggests substantial untapped pool depth for dedicated mental health queries.

### Candidate Query Patterns (UNTESTED — need validation)

```sql
-- Mental health by known tags (from deployed set)
SELECT id, first_name, last_name, primary_email, city, state, occupation, lead_score, tags
FROM people.people 
WHERE primary_email IS NOT NULL
  AND deceased IS NOT TRUE
  AND tags && ARRAY['psychologist','therapist','counselor','psychotherapist','gestalt','mental-health']::text[]
  AND first_name IS NOT NULL AND first_name != '' AND last_name IS NOT NULL AND last_name != ''
  AND city IS NOT NULL AND city != ''
ORDER BY created_date DESC
LIMIT 20;

-- Broader: include social workers, LMFT, LPC, LICSW tags
SELECT id, first_name, last_name, primary_email, city, state, occupation, lead_score, tags
FROM people.people 
WHERE primary_email IS NOT NULL
  AND deceased IS NOT TRUE
  AND tags && ARRAY['psychologist','therapist','counselor','psychotherapist','gestalt','mental-health','social_worker','lmft','lpcc','licsw','lpc']::text[]
  AND first_name IS NOT NULL AND first_name != '' AND last_name IS NOT NULL AND last_name != ''
  AND city IS NOT NULL AND city != ''
ORDER BY created_date DESC
LIMIT 20;

-- Licensed clinical social workers (often the largest mental health pool)
SELECT id, first_name, last_name, primary_email, city, state, occupation, lead_score, tags
FROM people.people 
WHERE primary_email IS NOT NULL
  AND deceased IS NOT TRUE
  AND tags && ARRAY['social_worker','clinical_social_worker','LICSW','LCSW']::text[]
  AND first_name IS NOT NULL AND first_name != '' AND last_name IS NOT NULL AND last_name != ''
ORDER BY created_date DESC
LIMIT 20;
```

**⚠️ Tag coverage unknown.** The people.people tag system may not have comprehensive mental health tagging. If dedicated queries return 0-2 results, the pool exists but is untagged — requiring occupation ILIKE fallback (slow) or professional association web scraping.

## Strategy for #108+

1. **Dedicated mental health tag queries first** — try all known tag combinations. If results are thin, the pool is real but poorly tagged.
2. **Cross-tag discovery** — check if mental health tags intersect with chiropractor, nurse, or business_owner tags for multi-license practitioners.
3. **Professional association scraping** — Minnesota Psychological Association, Minnesota Board of Behavioral Health, MN Board of Social Work — all have searchable licensee directories.
4. **Reserve pool** — Lisa Martinez, Rochelle Taube, Kristin Anderson (Edina wellness practitioners with 0 hits in leads file) are fresh for future cycles.
