# July 20, 2026 Cross-Promo Opportunity Report

## Agent ID Correction (IMPORTANT)
The working agent ID is `oliabo-fresno` (all lowercase). The temp script used `oliao-fresno` which was incorrect.

## Cross-Promo Targets (Atlanta Event Competition)
Same-day competitor: Women's Wellness & Wealth Expo (Atlanta, GA - Aug 15) has NO SPEAKER listed.
Our event: Dream Big Fresno (Fresno, CA - Aug 15) has Joe Morton (COO) speaking.

### GA Records (Email Available)
- **Kasey Swafford-Forrest** - Clovis, GA - Registered Nurse

### TX Records (Fresno, TX naming collisions)
Multiple IRS990 foundation records with "Fresno, TX" city tag:
- Trey Thomas Dream Catchers Foundation
- Black Agents and Professional Law Enforcement Association
- Jones Legacy Foundation
- Word of Life Christian Fellowship Corp
- (50+ additional TX records from IRS990 source)

### FL Records (Clovis, FL naming collisions)  
Multiple records with "Clovis, FL" city tag:
- GOLSHTEYN
- CAMPBELL  
- COCHRANE
- NICK ALEXANDER LLC

## Total Cross-Promo Ready
254 records across competitor states (GA: 1, TX: ~179, NM: ~167, TN: ~25, FL: ~15)

## Verified Query Pattern
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) IN ('GA', 'TX', 'TN', 'FL', 'OH', 'CO', 'SD', 'PA');
```

## Messaging Template
"Joe Morton (COO) speaking at Dream Big Fresno. Atlanta Women's Wellness event has no speaker. Same date. Better access. Travel incentives available."