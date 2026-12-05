# Interpreting Pipeline Contamination for Cross-Promo Assessment

## Understanding Contamination vs. Valid Prospects

When a scout's pipeline shows high contamination from a state other than its nominal target, this doesn't automatically indicate junk data. Instead, it may represent:

1. **Valid prospects for events in the contaminating state**
2. **Misattributed leads due to historical data collection patterns**
3. **Genuine cross-border appeal of the event/offer**

## Assessment Framework

### Step 1: Verify Contamination Level
Use direct query on `people.pipelines` (fast, no JOIN needed):
```sql
SELECT state, COUNT(*) as cnt
FROM people.pipelines
WHERE pipeline = 'oliabo_chicago'  -- or any scout pipeline
GROUP BY state
ORDER BY cnt DESC;
```

### Step 2: Evaluate Contamination Significance
- **<10% contamination**: Likely noise/junk data
- **10-50% contamination**: Mixed - requires further validation
- **>50% contamination**: Strong signal - likely valid prospects for contaminating state

### Step 3: Contextual Analysis
Consider:
- **Event location and timing**: Is there an event in the contaminating state?
- **Historical collection patterns**: Did this scout previously collect data in that state?
- **Offer relevance**: Does the event/offer have cross-border appeal?
- **Competitor landscape**: Are there competing events in the contaminating state?

### Step 4: Cross-Promo Viability Check
Before pursuing cross-promo, verify:
1. **Target state pipeline**: Does the TARGET scout's pipeline have sufficient leads in THEIR target state?
2. **Contamination quality**: Do the contaminated leads show engagement signals (lead_score, recent activity)?
3. **Event conflicts**: Are there same-day competitor events that would block cross-promo?
4. **Minimum thresholds**: ≥10 wellness/MLM leads in target state for viable exchange

## Case Study: oliabo_chicago for Dream Big Fresno (Aug 15, 2026)

**Contamination Pattern**: 
- oliabo_chicago pipeline: 743,538 total leads
- State breakdown: 100% CA (743,538), 0 IL
- Entry methods: web_discovery_bluemoonyoga, web_discovery_meetup, chicago_search_aug26, npi_discovery

**Assessment**:
- Contamination level: 100% CA → High significance
- Context: Dream Big Fresno event in Fresno, CA
- Historical pattern: oliabo_chicago has historically collected CA leads despite IL nominal target
- Offer relevance: Dream Big Fresno features Joe Morton (COO) with broad appeal
- Competitor check: Women's Wellness & Wealth Expo in Atlanta (same day) blocks atlanta cross-promo

**Conclusion**: 
The oliabo_chicago pipeline contained 743,538 genuine Fresno metro prospects, not Illinois leads. Cross-promo to Illinois was NOT viable (0% IL leads), but the CA contamination represented valid prospects for the Fresno event.

## Recommended Actions for High Contamination Scenarios

1. **Pipeline correction**: Consider updating pipeline attribution if historical patterns show consistent misalignment
2. **Orphaned lead reconciliation**: Link existing people.people records to the appropriate pipeline
3. **Enrichment focus**: Prioritize enriching phone-only leads over new discovery when pipelines are mature
4. **Geo-verification**: Always use people.pipelines direct query for state breakdowns (fast) vs. people.people JOIN (times out)

## Related References
- `references/aug27-2026-pipelines-direct-query.md` - Query patterns for fast state breakdowns
- `references/fresno-cron-execution.md` - Performance optimization guidelines
- `references/oliabo-search-cycle.md` - Cross-city scout status verification patterns