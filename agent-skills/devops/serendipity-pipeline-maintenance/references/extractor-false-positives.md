# Extractor False Positives — Known Bug

**Status**: Unfixed since Sep 6 2026
**Source**: Capture #40 diagnosis

## Three Root Causes

1. **Extractor regex** (`serendipity_extractor.py`): Keyword fallback patterns match dictionary/definitional content. Example: `r'BLM.*claim'` matches "BLM" appearing in dictionary entries about the Bureau of Land Management, not actual mining claim data.

2. **Verdict bug** (`assess_verdict()` line 424): Returns `'pursue'` if the word `'opportunity'` appears anywhere in findings text — even in definitional sentences like "Gold is a chemical element... opportunity for study".

3. **Cross-link bug** (`store_in_research_insights`): Sets `cross_link_target` column but never executes `UPDATE ... SET cross_linked=true`. Links are declared but never marked as resolved.

## Impact

- 75+ pending serendipity_intel tasks in public.tasks (Sep 4-17 2026) contain false findings
- Revenue potential = 'none' on all garbage digs (correctly identified but tasks still created)
- Oliabo and DealsDesk workers cannot process definitional text as actionable intel

## Detection

```sql
SELECT id, dig_topic, findings_summary, revenue_potential
FROM altair.mini_deep_digs
WHERE findings_summary ILIKE '%is a chemical element%'
   OR findings_summary ILIKE '%is a specialized electronic circuit%'
   OR revenue_potential = 'none';
```

## Documented False Positives

| Dig ID | Topic | What Was Actually Found |
|--------|-------|------------------------|
| 52 | Active BLM gold claim near Yuma, AZ | Wikipedia definition of gold (Au, element 79) |
| 53 | Forgotten patent US 7,234,567 | Wikipedia definition of GPU |

## Mitigation

1. Run detection query before integrating any dig
2. Filter `revenue_potential='none'` before task creation in `ecosystem_integration.py`
3. Fix extractor regex patterns to exclude dictionary/definitional text
4. Fix verdict to require proper nouns/dates/dollar amounts
5. Add substantive-content check to integration pipeline
