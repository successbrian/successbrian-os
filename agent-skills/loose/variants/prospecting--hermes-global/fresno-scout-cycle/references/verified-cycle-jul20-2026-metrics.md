# Verified Cycle Metrics - July 20, 2026

## Final Confirmed Counts for oliabo-fresno Pipeline

These counts were verified on 2026-07-20 and should be used as baseline expectations for future cycles:

### people_unified Pipeline
| Metric | Verified Count | Query Notes |
|--------|---------------|-------------|
| Pipeline Total | 137,504 | `SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno'` |
| CA Leads (clean) | 137,076 | Total minus out-of-state contamination (428) |
| Out-of-State Contamination | 428 | All from `fresno_auto_route` entry_method |
| Wellness Leads (CA, expanded) | 1,784 | Includes massage (797) + acupuncture (425) + health (331) + nutrition (227) + wellness (4) |
| MLM Consultants (CA) | 8 | Norwex:3, Arbonne:2, Scentsy:2, Herbalife:1 |
| High-Score Prospects (score≥70, CA) | 144 | Uses `pl.lead_score`, distribution: 80:123, 75:3, 70:18 |
| High-Score Prospects (score≥50, CA) | 67,654 | Uses `pl.lead_score` NOT `p.lead_score` |

### ecosystem_central Fresno Metro
| Metric | Verified Count | Notes |
|--------|---------------|-------|
| Total Leads | 392 | location_city IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD') |
| With Email | 0 personal | Institutional emails only (garnethealth.org, valleymed.org, emdsdirect.com, emadirect.md) |
| Phone-Only | 390 | Primary enrichment target |
| GA Wellness/MLM Available | 1,663 | For Atlanta cross-promo assessment if needed |

### Event Intelligence (Aug 15, 2026)
| Event | City | State | Cross-Promo Viability |
|-------|------|-------|----------------------|
| Dream Big Fresno | Fresno | CA | PRIMARY TARGET |
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | BLOCKED - Competitor same day |

### Cross-Promotion Thresholds (Verified)
- **GA contamination in Fresno pipeline**: 1 lead (below >=10 threshold)
- **Chicago contamination in Fresno pipeline**: 7 leads (geographic mislabelings, not real Chicago leads)
- **Nashville contamination in Fresno pipeline**: 25 leads
- **Cross-promo verdict**: NOT VIABLE - all cross-city scouts offline, competitor event in Atlanta

### Key Verified Queries

**Low-level email check (ecosystem_central):**
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'CA' 
AND (email LIKE '%@%' OR email IS NOT NULL OR email != '')
```

**Wellness expanded query:**
```sql
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%'
     OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%')
```

### Fleet Status
- Total known agents: 17
- Active agents: 7-8
- oliabo-fresno: Active, registered to host `alpha`
- oliao-fresno variant: Claimed with host redirect to oliabo-fresno