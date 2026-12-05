# Expanded Wellness Query Variants — Verified Jul 20, 2026

## Core Wellness Query (Original)
```sql
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) IN ('CA') 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' 
OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%')
```
**Verified count: 1,784 leads**

## Expanded Wellness Query (Chiropractor/Yoga/Coach)
```sql
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) IN ('CA') 
AND (p.occupation ILIKE '%chiropractor%' OR p.occupation ILIKE '%yoga%' 
OR p.occupation ILIKE '%coach%' OR p.occupation ILIKE '%nutrition%' 
OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%')
```
**Verified count: 3,261 leads (Jul 20, 2026)**

## Difference Analysis
Adding `%chiropractor%` and `%yoga%` expands the wellness lead pool by ~1,477 leads.
- Chiropractors: D.C. - Chiropractor (wellness-aligned, often interested in holistic products)
- Yoga instructors: Wellness-focused occupation cluster

## GA Wellness/MLM Verification Query
```sql
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'GA' 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
OR p.occupation ILIKE '%mlm%' OR p.occupation ILIKE '%nutrition%' 
OR p.occupation ILIKE '%coach%')
```
**Verified count: 0 wellness/MLM leads in GA (Jul 20, 2026)**

## Recommendations
- Use core wellness query for high-priority targets (wellness/fitness explicitly in title)
- Use expanded query for broader outreach including complementary occupations
- Always verify competitor-state wellness/MLM leads before cross-promo decisions