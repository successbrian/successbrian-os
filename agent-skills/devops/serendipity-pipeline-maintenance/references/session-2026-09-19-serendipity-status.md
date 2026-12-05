# Serendipity Pipeline Status — Sep 19 2026

## Context
`ecosystem_integration.py process` run at Sep 19 ~01:22 CDT. Found 2 completed digs (IDs 52, 53), both already integrated → 0 new pipeline tasks. Full pipeline audit reveals systemic quality failure.

## Key Data Points

### Capture Queue State
- Total captures: 57 (40 completed, 8 archived, 9 never dug)
- Sep 17 burst: 8 captures, ALL titled "Potential mineral opportunity detected", priority 8, ALL archived without digs
- All priority ≥8 captures have revenue_potential='none'
- Queue is empty — no pending captures

### Dig Quality
- 40 mini deep digs completed (12 DEEP avg 4 rounds, 28 SHALLOW avg 2 rounds)
- 104 total dig rounds
- **22 dig rounds contain "Gold is a chemical element" as key findings** — definitional/encyclopedia content
- Dig #52 (BLM gold claim): Both rounds returned Wikipedia gold chemistry
- Dig #53 (patent): Both rounds returned Wikipedia GPU definition
- Dig #40 (meta-diagnosis of extractor): Returned biomineralization Wikipedia content — even the system's own diagnosis got false-positified

### Confirmed Root Cause
- Extractor model qwen2.5:7b via Ollama (127.0.0.1:11434) is NOT falling back to keyword extraction
- The LLM IS being called but returns definitional content as valid classifications
- The extractor regex `r'BLM.*claim'` matches "BLM" in dictionary entries, not actual claim data
- Capture #40 explicitly documents this (status: completed, priority 9) but no corrective action was taken

### Ecosystem Integration Script
- Ran cleanly, correctly deduplicated existing digs
- 0 new tasks because all recent digs had revenue_potential='none'
- The `revenue_potential='none'` filter is working correctly — the problem is upstream at extraction quality

### Pending Tasks (A2A Routing Failures)
5 PENDING tasks from meghan-alpha:
1. ALL 16 agents have callback_url=NULL — hub cannot push messages
2. lyra-health offline (last heartbeat Sep 18 19:15 UTC) with 156 stuck messages
3. AnythingLLM connection refused at 100.118.53.47:3001 for 24+ days
4. trafficstreemz death-loop — 55 messages stuck in pending (30+ min)
5. 8 agents sending traffic but not registered in hub (vault-reader sent 135 messages)

## Detection Query (run before integrating any dig)
```sql
SELECT id, dig_topic, revenue_potential
FROM altair.mini_deep_digs
WHERE findings_summary ILIKE '%is a chemical element%'
   OR findings_summary ILIKE '%is a specialized electronic circuit%'
   OR findings_summary ILIKE '%is the process by which living organisms%'
   OR revenue_potential = 'none';
```

## Related
- See `references/extractor-false-positives.md` for Sep 6 diagnosis and 3 root causes
- Capture #40: "Serendipity extractor LLM fallback generating false-positive mineral claims from dictionary/definitional content" — confirmed Sep 19
