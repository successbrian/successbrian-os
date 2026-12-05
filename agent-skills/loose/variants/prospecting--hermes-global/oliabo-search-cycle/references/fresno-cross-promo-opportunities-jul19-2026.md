# Fresno Cross-Promo Opportunities — Jul 19, 2026

## Context
When Atlanta has a same-day competitor event (Aug 15, 2026), OOS Fresno leads become cross-promo targets.

## Out-of-State Contamination Breakdown (Jul 19 finding)
| State | Lead Count |
|-------|------------|
| TX    | 179        |
| NM    | 167        |
| TN    | 25         |
| FL    | 15         |
| OH    | 13         |
| CO    | 12         |
| IL    | 7          |
| SD    | 6          |
| PA    | 3          |
| GA    | 1          |

## Cross-Promo Opportunity Query
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation, p.lead_score, p.primary_email
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) NOT IN ('CA')
  AND p.lead_score > 50
ORDER BY p.lead_score DESC;
```

## Jul 19, 2026 High-Score OOS Leads (Score 50+)
- **Kasey Swafford-Forrest** | Clovis, GA | Registered Nurse (55) — **TARGET for Atlanta promo**
- **Hilary Allen** | Clovis, IL | Dentist (55) — Atlanta promo target
- **Nikhilesh Choudhary** | Clovis, IL | Dentist (55) — Atlanta promo target  
- **Aditya Desai** | Clovis, IL | Dentist, General Practice (55) — Atlanta promo target
- **Sumayia Elnur** | Clovis, IL | Dentist (55) — Atlanta promo target
- **Simranpreet Brar** | Fresno, IL | Nurse Practitioner, Family (55)
- **Panah Nabili** | Fresno, IL | Podiatrist, Foot & Ankle Surgery (55)

## Strategic Note
GA lead (Kasey Swafford-Forrest) should be tagged for Atlanta cross-promo messaging when the Women's Wellness & Wealth Expo & Retreat runs same-day as Dream Big Fresno.