# Atlanta GA Contamination Verification - Jul 20, 2026

## Atlanta Scout Pipeline Status
- **Pipeline oliabo_atlanta**: 100 leads
- **State breakdown**: All 100 leads are CA-contaminated (0 GA leads)
- **GA wellness/MLM leads in pipeline**: 0

### Query Used
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
-- Result: 100

SELECT p.state, COUNT(*) FROM people.pipelines pl 
JOIN people.people p ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_atlanta' 
GROUP BY p.state;
-- Result: CA,100 (all CA-contaminated)
```

## ecosystem_central GA Wellness/MLM Opportunity

While Atlanta scout has CA-contamination issues, ecosystem_central contains GA wellness/MLM leads for cross-promo intel.

### Query
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
  AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
       OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
       OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

### Result: 1,663 GA wellness/MLM records available

### GA Metro Breakdown
| City | Count |
|------|-------|
| Atlanta | 548 |
| Alpharetta | 177 |
| Roswell | 154 |
| Marietta | 127 |
| Decatur | 114 |

## Cross-Promo Verdict

**NOT VIABLE** for Aug 15 cross-promo to Atlanta:

1. **Atlanta scout has 100 leads but all are CA-contaminated** - no GA leads to promote
2. **Competitor event same day**: Women's Wellness & Wealth Expo & Retreat on Aug 15 in Atlanta
3. **GA contamination in Fresno pipeline**: 1 lead (Registered Nurse, non-wellness/MLM) - below ≥10 threshold
4. **ecosystem_central GA leads exist** (1,663) but Atlanta scout cannot use them due to contamination

## Key Finding

The Atlanta scout's 100 leads are all California-based contamination, meaning:
- Atlanta scout cannot promote to GA audience
- GA audience (1,663 wellness/MLM leads) remains in ecosystem_central
- Cross-promo to Atlanta for Aug 15 event is blocked by both contamination AND competitor event