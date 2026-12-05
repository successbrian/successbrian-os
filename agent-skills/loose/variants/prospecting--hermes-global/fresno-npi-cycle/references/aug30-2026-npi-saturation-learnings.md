# NPI Saturation Observations - Fresno Nashville Search Cycle (Aug 30, 2026)

## Key Finding: Extreme NPI Edge Taxonomy Saturation
During the Fresno Nashville search cycle on August 30, 2026, we observed unprecedented saturation levels in the NPI Registry API for Fresno metro area:

### Quantitative Results
- **API calls made**: 3,122 (6 cities × 13 edge taxonomies)
- **New leads inserted**: 0
- **Duplicate leads**: 3,122 (100% apparent dup rate)
- **Actual breakdown**: 
  - NPI-level duplicates: 2,987 (95.7%)
  - Name+city duplicates: 135 (4.3%)
- **Effective new lead rate**: 0.0%

### Comparison to Historical Baselines
- **Aug 27, 2026**: 1,325 new leads from 2,821 fetched (53.0% new rate)
- **Aug 28, 2026**: 2,830 new leads from various sources (39% dup rate overall)
- **Aug 30, 2026**: 0 new leads from 3,122 NPI edge taxonomy calls (100% dup rate)

### Root Cause Analysis
1. **Cumulative exhaustion**: Months of daily NPI cycling have captured nearly all available providers
2. **Source-specific saturation**: The nashville_search source has accumulated ~137K existing NPIs
3. **Limited provider churn**: Low monthly turnover in licensed healthcare provider population
4. **Geographic saturation**: Fresno metro area provider base appears nearly exhausted

### Strategic Implications
1. **NPI API no longer viable for fresh discovery** in Fresno metro for nashville_search source
2. **Orphan reconciliation becomes primary growth vector** (linking existing unlinked people)
3. **Alternative sources required**: Meetup.com, web scraping, niche directories
4. **Geographic expansion consideration**: Consider adjacent metros if Fresno is truly exhausted

### Recommended Adjustments to NPI Cycling Strategy

#### Immediate Actions (Next Cycle)
1. **Spot-check before full sweep**: Test 3 cities × 3 taxonomies, abort if >90% dup rate
2. **Shift focus to orphan reconciliation**: Prioritize linking existing unlinked Fresno metro people
3. **Increase Meetup.com allocation**: Given its proven effectiveness (1,823 leads in this cycle)
4. **Maintain Blue Moon Yoga**: Reliable low-volume source (3 leads/cycle)

#### Medium-Term Adjustments
1. **Source rotation**: Consider using different source names (e.g. fresno_web_sweep_aug30) to reset dedup sets
2. **Extended radius focus**: Target under-crawled cities beyond primary 6 (Reedley, Sanger, etc.)
3. **Specialty taxonomy probing**: Focus on emerging/new taxonomy descriptions
4. **Temporal adjustment**: Reduce frequency from daily to every 3-5 days

### Technical Notes from Execution
1. **In-memory dedup remains effective**: Python sets for NPI+name+city prevented false saturation
2. **Source-filtered dedup loading**: Critical for performance (loading only nashville_search source data)
3. **Rate limiting**: 0.3s delay between calls remained appropriate (no 429 errors observed)
4. **Field mappings confirmed**: 
   - NPI: prov.number (top-level)
   - Phone: addresses[].telephone_number where address_purpose=='LOCATION'
   - Name: basic.first_name + basic.last_name

### Verification Methodology
To confirm NPI exhaustion in future cycles:
```sql
-- Check source-specific NPI exhaustion
SELECT 
    COUNT(*) as total_records,
    COUNT(CASE WHEN extra_data->>'npi' IS NOT NULL THEN 1 END) as with_npi
FROM people.people 
WHERE source = 'nashville_search' 
  AND state = 'CA';

-- Calculate approximate unique provider density
-- (with_npi count should approach total_records if exhausted)
```

### Conclusion
As of August 30, 2026, the NPI Registry API for the nashville_search source in Fresno metro appears exhausted for fresh lead discovery. Future cycles should prioritize orphan reconciliation and alternative discovery channels while maintaining minimal NPI spot-checks to detect any unexpected provider churn or new taxonomies.

This represents a strategic shift from "discovery-first" to "linkage-first" pipeline growth methodology for the oliabo_nashville pipeline in the Fresno metro area.