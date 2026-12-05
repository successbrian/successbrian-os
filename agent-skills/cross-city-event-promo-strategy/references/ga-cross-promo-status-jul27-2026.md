# GA Cross-Promo Status Update - July 27, 2026

## Current Status (Verified Jul 27)

| Scout | Hub Status | Target State Leads | GA Wellness/MLM in Pipeline |
|-------|------------|-------------------|---------------------------|
| oliabo-fresno | Active | CA: 137,504 | 0 |
| oliabo-atlanta | NOT REGISTERED | GA: 0 | 0 |
| oliabo-nashville | NOT REGISTERED | TN: 0 | N/A |
| oliabo-chicago | NOT REGISTERED | IL: 0 | N/A |

## Ecosystem Central GA Wellness/MLM (Jul 27, 2026)

**Important distinction:** GA wellness/MLM leads exist in `ecosystem_central.lead_scraper.oliabo_leads` (1,704 total) but these are NOT connected to the `oliabo_atlanta` pipeline. They are separate contamination sources.

| Metric | Value |
|--------|-------|
| GA total leads in ecosystem_central | 2,795 |
| GA wellness/MLM leads in ecosystem_central | 1,704 |
| GA leads with verified emails | 575 |
| Email coverage percentage | 33.7% |

**Threshold verification:** Despite 1,704 GA wellness/MLM leads in ecosystem_central, the `oliabo_atlanta` pipeline has 0 GA leads because all 100 pipeline records are CA-contaminated.

## Aug 15 Event Conflict

| Event | Location | Speaker | Cross-Promo Status |
|-------|----------|---------|-------------------|
| Dream Big Fresno | Fresno, CA | Joe Morton (COO) | PRIMARY TARGET ✓ |
| Women's Wellness & Wealth Expo & Retreat | Atlanta, GA | None listed | SAME-DAY COMPETITOR |

## Cross-Promo Decision Matrix

| Factor | Status | Impact |
|--------|--------|--------|
| Atlanta scout registered on hub | ❌ NOT REGISTERED | Cannot receive cross-promo messages |
| GA contamination in Fresno pipeline | ✅ 1 record (healthcare, not wellness/MLM) | 0 wellness/MLM leads to target |
| Same-day competitor event | ✅ CONFIRMED (Women's Wellness & Wealth) | Message conflict on Aug 15 |
| Email coverage on GA leads | ✅ 575/1704 (33.7%) | Below 50% threshold |

**Cross-promo VIABILITY: ❌ BLOCKED**

- Atlanta scout offline → Cannot receive cross-promo
- Same-day competitor event → Message conflict
- GA contamination = 0 wellness/MLM in oliabo_atlanta pipeline → No actionable leads

## Query Pattern for GA Wellness/MLM in Ecosystem Central

```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'GA' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%');

-- Email coverage:
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'GA' 
AND email IS NOT NULL AND email != '' AND email ~ '@[a-zA-Z0-9]';
```

## Summary

The ecosystem_central GA leads (1,704 wellness/MLM) are actionable only if:
1. Atlanta scout becomes registered on the hub, OR
2. Fresno scout can directly target GA records via separate outreach channel

Current cycle recommends Fresno-only targeting until Atlanta scout comes online.