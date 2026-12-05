# Cross-City Scout Verification - July 20, 2026

## Verified Cross-City Status (Jul 20, 2026)

### Nashville Scout (`oliabo-nashville`)
- **Hub Status:** OFFLINE (no heartbeat activity)
- **Pipeline Leads:** 0 in `oliabo_nashville` pipeline
- **Aug 15 Event:** NONE — Last event was Oliabo Brentwood TN on June 26, 2026
- **Cross-Promo Viability:** NOT VIABLE

### Atlanta Scout (`oliao-atlanta`)
- **Hub Status:** OFFLINE (stale registration, expired heartbeat)
- **Pipeline Leads:** 0 in `oliabo_atlanta` pipeline
- **Aug 15 Event:** Women's Wellness & Wealth Expo & Retreat (SAME-DAY competitor)
- **Cross-Promo Viability:** NOT VIABLE (0 GA wellness/MLM leads in Atlanta pipeline)

### Chicago Scout (`oliao-chicago`)
- **Hub Status:** OFFLINE
- **Last Event:** June 24, 2026 (completed)
- **Cross-Promo Viability:** Historical reference only

## Contamination Check SQL (Verified Jul 20)

```sql
-- Out-of-state contamination with source breakdown
SELECT p.state, COUNT(*) as count,
       STRING_AGG(DISTINCT p.source, ', ') as sources
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND p.state IS NOT NULL
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state
ORDER BY COUNT(*) DESC;

-- Specific state contamination check
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation, p.source
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'GA';
-- Result: Kasey Swafford-Forrest (Clovis, GA, Registered Nurse) - healthcare, NOT wellness/MLM
```

## Cross-Promo Threshold Rule (Active)
- **Minimum wellness/MLM leads in contaminated state:** ≥10 required
- **Email coverage minimum:** ≥50% of contaminated leads
- **Scout status:** Must be active for genuine competition

**Jul 20 Status:** All thresholds NOT MET — No cross-promo action required.