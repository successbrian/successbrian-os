# Enrichment-People Heartbeat 2026-09-16 19:50 CDT

## Results
- 50 records from people.people (24h cohort, Edina MN/MO) enriched via Ollama qwen2.5:7b
- Occupations filled: 50/50 (Software Engineer 15, Real Estate Agent 9, Data Analyst 8, Data Scientist 6, Data Entry Clerk 4, Accountant 3, Retail Manager 2, Software Developer 2, IT Manager 1)
- 0 emails/phones/addresses added (msv_queue denied gamma_fleet, Holehe/Thatsthem bot-detected)
- Quality gate FAILED (0% contact completeness < 80%) — all flagged for secondary enrichment
- 0 timeouts, 0 errors
- Batch loss check: 0 orphaned records

## Technical Details
- Method: Ollama REST API (http://127.0.0.1:11434/api/generate) via Python urllib
- Performance: 50 records in 197s (~3.9s/record with warm model)
- Cold start: ~37s for first REST API call (model load in ollama serve process)
- Subprocess `ollama run` alternative: ~20s/record (model reload each time)
- DB updates: per-record commit via psycopg2, enrichment_state='partial' (NOT 'ollama_occupation' — CHECK constraint violation)
- Transaction pitfall: SELECT from msv_queue (permission denied) aborts the connection transaction — subsequent writes fail. Fix: write second_brain separately or use a separate connection for external API work.
