# Msv_Verified Source Contamination Analysis — July 19, 2026

## Finding

Re-checking the `msv_verified` source (67,552 records in oliabo_fresno pipeline) reveals:

| State | Count |
|-------|-------|
| CA | 67,502 |
| TN | 24 |
| NULL | 26 |

## Correction to Skill Documentation

The skill previously documented msv_verified as having "TX/NM contamination" but the actual contamination is **24 TN records only** (0.035% of source).

## Contamination Types

- **TX/NM contamination in skill docs:** Incorrect. The thatsthem sources exhibit TX/NM contamination, not msv_verified.
- **Actual msv_verified contamination:** Minimal TN contamination where "Fresno" or "Clovis" city names appear in Tennessee records.

## Query Used

```sql
SELECT 
    COUNT(*) FILTER (WHERE UPPER(p.state) = 'CA') as ca,
    COUNT(*) FILTER (WHERE UPPER(p.state) = 'TN') as tn,
    COUNT(*) FILTER (WHERE p.state IS NULL) as null_state,
    COUNT(*) FILTER (WHERE p.state IS NOT NULL AND UPPER(p.state) != 'CA') as other_state
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.source = 'msv_verified';
```

## Recommendation

msv_verified is a clean source for CA Fresno metro targeting. Focus contamination cleanup efforts on:
1. irs990 (274 TX/NM/OH/PA/SD records)
2. thatsthem_relative (58 NM/TX/OH records)  
3. thatsthem_split (36 NM/TX records)