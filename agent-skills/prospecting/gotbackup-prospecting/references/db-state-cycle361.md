# Cycle #361 — DB State (Aug 12, 2026 ~6am)

## MASSIVE POOL REVISION: 174 → 1,049

The Cycle #360 estimate of "174+ named undeployed" was based on a narrow taxonomy query. Running a broader query across ALL MLM/wellness-adjacent taxonomies (wellness, mlm, network, marketing, health, fitness, coach, nutrition, yoga, massage, beauty, skin, essential, supplement, natural, organic, life coach, herbal) revealed the true pool size:

| Metric | Cycle #360 Estimate | Actual (Cycle #361) |
|--------|-------------------|---------------------|
| Total fresh candidates | ~174 | **1,049** |
| Named (first + last) | ~174 | **304** |
| Unnamed (no name fields) | 0 | **745** |
| Gmail users | ~52 (30%) | **267** (25%) |
| Yahoo users | ~52 (30%) | **282** (27%) |
| AOL users | ~35 (20%) | **183** (17%) |
| Hotmail/Outlook | ~35 (20%) | **153** (15%) |

## Korean MLM Cluster

41 Korean-surnamed named leads discovered:
- **Kim: 18** (13 Gmail — amplifier tier)
- **Chang: 16** (9 Gmail)
- Jung, Choi, Park, Lee, Kang, Han, Song, Oh, Yoon, Hwang, Shin: 7 more

Korean MLM networks (Atomy, Unicity, etc.) are extremely tight-knit — one conversion cascades. The Kim cluster alone (18 people) is a self-contained network effect play.

## Current DB State (Post-Cycle #361)

| Source | Total | Deployed | Remaining | Quality |
|--------|-------|----------|-----------|---------|
| oliabo_leads (MLM/Wellness named) | 304 | 186 | **294** | 🟢 Good |
| oliabo_leads (MLM/Wellness unnamed) | 745 | 0 | **745** | 🟡 Needs enrichment |
| oliabo_leads (business/chamber/education) | ~100 | ~100 | ~0 | Depleted |
| enriched_leads (real_estate/realtor) | 369 | ~100 | ~269 | 🔴 Junk (vendor emails) |
| enriched_leads (mlm) | 697 | ~697 | ~0 | Depleted |
| enriched_leads (lender/funding) | 605 | ~500 | ~105 | 🟡 Unknown |
| oliabo_edina_leads | ~40 | ~40 | ~0 | Depleted |
| people_unified.people.people | 203M+ | — | — | 🔴 Timeout blocked |

## Lead Numbering

- Last deployed: #3410-#3419 (Cycle #361)
- Total leads: 1,792
- Next cycle starts at: #3420

## Email Cross-Reference Query (BROAD TAXONOMY)

The query that revealed the true pool size:

```sql
SELECT id, first_name, last_name, email, phone, taxonomy_description
FROM public.oliabo_leads
WHERE email IS NOT NULL AND email != ''
  AND email NOT LIKE '%@yourdomain%'
  AND email NOT LIKE '%support@%' AND email NOT LIKE '%sales@%'
  AND email NOT LIKE '%info@%' AND email NOT LIKE '%help@%'
  AND email NOT LIKE '%hello@%' AND email NOT LIKE '%contact@%'
  AND email NOT LIKE '%admin@%' AND email NOT LIKE '%noreply@%'
  AND taxonomy_description IS NOT NULL AND taxonomy_description != ''
  AND (LOWER(taxonomy_description) LIKE '%wellness%'
    OR LOWER(taxonomy_description) LIKE '%mlm%'
    OR LOWER(taxonomy_description) LIKE '%network%'
    OR LOWER(taxonomy_description) LIKE '%marketing%'
    OR LOWER(taxonomy_description) LIKE '%health%'
    OR LOWER(taxonomy_description) LIKE '%fitness%'
    OR LOWER(taxonomy_description) LIKE '%coach%'
    OR LOWER(taxonomy_description) LIKE '%nutrition%'
    OR LOWER(taxonomy_description) LIKE '%yoga%'
    OR LOWER(taxonomy_description) LIKE '%massage%'
    OR LOWER(taxonomy_description) LIKE '%beauty%'
    OR LOWER(taxonomy_description) LIKE '%skin%'
    OR LOWER(taxonomy_description) LIKE '%essential%'
    OR LOWER(taxonomy_description) LIKE '%supplement%'
    OR LOWER(taxonomy_description) LIKE '%natural%'
    OR LOWER(taxonomy_description) LIKE '%organic%'
    OR LOWER(taxonomy_description) LIKE '%life coach%'
    OR LOWER(taxonomy_description) LIKE '%herbal%')
ORDER BY id
```

## people_unified Status

Still timing out at 30s. Last ANALYZE: Aug 11. Last VACUUM: Aug 10. Last autovacuum: Aug 1 (11 days stale — the root problem). 389K dead tuples, 203M live. VACUUM ANALYZE kicked off background at Cycle #361 — check status before next cycle's nurse/teacher queries.
