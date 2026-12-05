# Fresno Scout Cycle — Aug 26, 2026

## Cycle Summary
- **New web leads discovered:** 18 real-person leads (after dedup + garbage cleanup)
- **Orphans reconciled:** 147 (linked via `IN (SELECT)` subquery pattern)
- **Garbage cleaned:** 10 business-name inserts + 12 duplicate inserts
- **A2A delivery:** ✅ sent=true (altair)
- **agent_reports INSERT:** ✅ INSERT 0 1

## Working Sources (Static HTML, No JS)
| Source | URL | Yield | Technique |
|--------|-----|-------|-----------|
| NHI.edu | `/about-massage-schools/our-people/massage-therapy-instructors/clovis-fresno-massage-school` | 3 new instructors | `title=""` attribute regex `([A-Z][a-z]+ [A-Z][a-z]+(?: [A-Z][a-z]+)?)` |
| Four Corners Yoga | `fourcornersyoga.com/team/` | 12 instructors | `<h2/<h3>` heading extraction |
| Blue Moon Yoga | `bluemoonyogastudios.com/meet-the-team/` | 59 names (pre-existing) | WordPress `data-bg` filename extraction |
| Meetup.com find | `meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords=[kw]` | 3 members | `__NEXT_DATA__` JSON walk, `Member:ID → name` pattern |
| Zen Den Studio | `zendenstudio.wixsite.com/zen-den-studio/` | 5 names | `<h3>` heading extraction |
| lifecoachjanelle.com | `lifecoachjanelle.com/` | 1 (pre-existing) | Email `janellescheper@gmail.com` found in JS, name from email local part |

## Blocked Sources (This Session)
- SearXNG: raw IP blocked by Tirith
- NPI Registry: 100% saturated — 0 new from all 16 core wellness taxonomies
- Tower Yoga (`toweryogafresno.com`): curl returns 179 bytes (intermittent Cloudflare block)
- KFSN.com: curl returns 266 bytes
- findyourtrainer.com: 128 bytes
- HealthProfs.com: 146 bytes (Cloudflare)
- Noomii.com coach search: 728 bytes (blocked)
- TherapyRoute.com: 148KB but no person names (JSON noise only)
- Individual Meetup group pages: 0 bytes (blocked)

## Key Techniques

### 1. Orphan Reconciliation: `IN (SELECT)` vs JOIN
The `LEFT JOIN people.people p JOIN people.pipelines pl ON p.id=pl.person_id` pattern timed out at 30s on the 200M-row table. The fix:

```sql
-- Slow — JOIN times out
SELECT COUNT(*) FROM pipelines p
JOIN people peo ON p.person_id=peo.id
WHERE p.pipeline='oliabo_nashville' AND peo.state='CA';

-- Fast — subquery on pipelines, IN on indexed person_id  
SELECT COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_nashville'
  AND person_id IN (SELECT id FROM people.people
                     WHERE state='CA' AND LOWER(city) IN ('fresno','clovis','madera','visalia','tulare','hanford'));
```

### 2. Garbage Name Filter (GARBAGE_WORDS)
Business names from directory sites match the `([A-Z][a-z]+ [A-Z][a-z]+)` regex. Filter BEFORE insert:

```python
GARBAGE_WORDS = {
    'Staff','Team','About','Contact','Owner','Manager','Director','Founder',
    'Floor','Spa','Massage','Love','Healing','Thai','Places','Nails','Dev',
    'Floors','Spa','The','Nearby','Popular','Employers','Heavenly','Jamjuree',
    'Privacy','Policy','Terms','Conditions','Newsletter','Archives','Funeral',
    'Chapel','Center','Clinic','Studio','Group','Health','Inc','Lcsw','Lmft',
    'Products','Distribution','Visit','Hire','Top','Ye','Olde','Car',
    # Full set in references/garbage-name-filter.md under people-unified
}
```

### 3. Duplicate Record Cleanup
Same-name multi-word last names ("Star Golden", "Ramirez Rubio") caused duplicates when the same page was crawled twice. Clean up:

```sql
WITH dupes AS (
  SELECT id,
    ROW_NUMBER() OVER (
      PARTITION BY LOWER(first_name), LOWER(last_name), city, state, source 
      ORDER BY id
    ) as rn
  FROM people.people
  WHERE source='nashville_search' AND city='Fresno' AND state='CA'
    AND created_date > CURRENT_DATE - INTERVAL '1 day'
)
DELETE FROM people.phones WHERE person_id IN (SELECT id FROM dupes WHERE rn > 1);
DELETE FROM people.pipelines WHERE person_id IN (SELECT id FROM dupes WHERE rn > 1);
DELETE FROM people.people WHERE id IN (SELECT id FROM dupes WHERE rn > 1);
```

## Final Pipeline State (Aug 26, 2026)
- **Pipeline total:** 841,889
- **Fresno metro linked:** 747,403
- **Total Fresno metro people:** 743,094 (across ALL cities, ALL sources)
- **Fresno metro with valid email:** 86,483
- **New suspect leads today (after cleanup):** 18 unique

## NPI Saturation Status
Reconfirmed Aug 26, 2026: NPI Registry API is 100% saturated for Fresno metro. All 16 core wellness taxonomies (physician, chiropractor, nutritionist, massage therapist, dietitian, etc.) across 6 cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) return 0 net-new providers. The v6 verification crawl (5,341 providers fetched) confirmed 0 new. Extended clinical taxonomies (orthopedic, wound care) yielded 38 new in the Aug 22 cycle — these may still have limited capacity.
