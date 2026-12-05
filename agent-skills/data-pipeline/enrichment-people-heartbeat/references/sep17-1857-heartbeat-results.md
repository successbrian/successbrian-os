# Enrichment-People Heartbeat 2026-09-17 18:57 CDT

## Results
- 50 records from people.people (24h cohort, Edina MN/MO) enriched via Ollama qwen2.5:7b
- Occupations filled: 50/50 (32 Real Estate Agent, 12 Data Analyst, 3 Data Entry Clerk, 3 Software Engineer)
- 0 emails/phones/addresses added (msv_queue denied, Holehe/Thatsthem blocked)
- Quality gate FAILED (0% contact completeness < 80%) — all flagged for secondary enrichment
- 0 timeouts, 0 errors
- Batch loss check: 0 orphaned records

## Technical Details
- Method: Ollama REST API (http://127.0.0.1:11434/api/generate) via Python urllib
- Performance: 50 records in 197s (~3.9s/record with warm model)
- Cold start: ~37s for first REST API call (model load in ollama serve process)
- Subprocess `ollama run` alternative: ~20s/record (model reload each time)
- DB updates: per-record commit via psycopg2, enrichment_state='partial' (NOT 'ollama_occupation' — CHECK constraint violation)
- Script crashed at final second_brain write due to transaction abort (msv_queue SELECT error); fixed by writing second_brain separately
