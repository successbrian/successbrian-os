# Atlanta GA Wellness Leads in Ecosystem Central (Jul 20, 2026)

## Finding
While Atlanta scout (oliabo-atlanta) is OFFLINE, ecosystem_central contains GA leads that could inform cross-promo strategy if Atlanta comes online.

## GA Wellness/MLM Leads in Ecosystem Central
| Source | Wellness/MLM Leads | With Email |
|--------|-------------------|------------|
| Total GA wellness/MLM | 1,586 | 276 (17%) |

## Sample GA Leads with Emails (Wellness/MLM)
```
Fabiola Thrive Wellness|Alpharetta|Acupuncture and Wellness
Dr. La Ogunsemore|Atlanta|Wellness professional - Dr. title
Carlos Brown|Atlanta|Fitness and Wellness Coach
Lovemore Holistic Health|Sandy Springs|Holistic Health Practitioner
Samantha P Williams|Atlanta|Wellness Advocate - Social Psychologist
```

## Query Pattern
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'GA' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%mlm%' 
     OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
     OR notes ILIKE '%nutrition%')
```

## Action Item
If Atlanta scout comes online before Aug 15:
- Target these 276 GA wellness/MLM leads for same-day competitor messaging
- Atlanta event (Women's Wellness & Wealth Expo) has NO listed speakers vs Joe Morton (COO) at Dream Big Fresno