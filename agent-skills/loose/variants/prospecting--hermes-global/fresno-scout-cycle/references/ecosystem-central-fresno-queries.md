# Ecosystem Central Fresno Metro Lead Queries (Nashville Scout)

## Key Discovery — Jul 20, 2026

When working with `oliabo_nashville` pipeline, the ecosystem_central database contains Fresno metro leads with critical gaps.

**Verified Results (Jul 20, 2026):**
| Query Type | Result |
|------------|--------|
| Total Fresno metro leads (`city` column) | 24,864 |
| Leads with personal emails | 0 |
| Leads with phones | 504 |
| NPI-sourced high-value targets | 8,659 |

### NPI Source Breakdown (High-Value Wellness Targets)
| Taxonomy | Count | MLM Opportunity |
|----------|-------|-----------------|
| Chiropractors | 2,085 | HIGH - frequent MLM crossover |
| Nutritionists/Dietitians | 2,445 | HIGH - supplement/wellness focus |
| Physicians | 4,129 | MEDIUM - health interest, lower MLM conversion |

### Critical Finding: Only System Emails Present

The 4 email addresses found are NPI system emails (domains like `direct.garnethealth.org`, `emdsdirect.com`, `emadirect.md`). These are NOT suitable for outreach.

**Verification query:**
```sql
SELECT full_name, email, notes 
FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD')
AND email ~ '@' 
LIMIT 5;
```

## SQL Query Patterns

```sql
-- Total Fresno metro leads in ecosystem_central
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD');

-- Leads with phones (phone-only outreach)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD') 
AND phone != '';

-- NPI-sourced leads by taxonomy
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE source = 'npi_fresno_metro' AND notes ILIKE '%nutritionist%';
```

## Actionable Insight

The `npi_fresno_metro` source provides 23,013 phone-only leads. For outreach:
1. Use phone-based outreach for immediate contact (501 leads)
2. Run Meghan's people-scout enrichment pipeline for email discovery
3. Prioritize chiropractors and nutritionists for MLM crossover targeting