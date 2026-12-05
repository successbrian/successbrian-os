# False-Positive Detection — Serendipity Pipeline

**Created**: Sep 18 2026
**Status**: CRITICAL — known unfixed bug

## Problem

The serendipity extractor generates false-positive findings from dictionary/encyclopedia definitions instead of real intelligence. Documented in Capture #40 (Sep 6 2026), remains unfixed as of Sep 18.

## Root Causes (Capture #40)

1. **Extractor regex**: Keyword fallback patterns (`r'BLM.*claim|mining.*claim'`) match dictionary/definitional text, not real claims
2. **Verdict bug**: `assess_verdict()` line 424 returns `'pursue'` if `'opportunity'` appears anywhere in findings (even definitional text)
3. **Cross-link bug**: `store_in_research_insights` sets `cross_link_target` but never UPDATEs `cross_linked=true`

## Detection Queries

### Find generic/encyclopedic findings
```sql
SELECT id, dig_topic, findings_summary, revenue_potential
FROM altair.mini_deep_digs
WHERE findings_summary ILIKE '%is a chemical element%'
   OR findings_summary ILIKE '%is a specialized electronic circuit%'
   OR findings_summary ILIKE '%is a%element%'
   OR revenue_potential = 'none'
ORDER BY created_at DESC;
```

### Detection heuristic
If Round 1 answers contain Wikipedia-style definitions (no proper nouns, no dates, no dollar amounts) instead of specific claims, flag the dig as false-positive.

## Impact

False findings propagate to public.tasks as serendipity_intel tasks. Workers can't process garbage intel. Backlog grows — 75+ pending tasks as of Sep 17 2026.

## Documented Examples

- **Dig 52**: "Active BLM gold claim near Yuma, AZ" → findings: definitions of gold (Au, chemical element)
- **Dig 53**: "Forgotten patent US 7,234,567" → findings: definitions of GPU (graphics processing unit)
