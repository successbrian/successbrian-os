# Enrichment Stalemate — Nov 15 2026

## People People Schema (ecosystem_central)
`public.people_people`: person_id(uuid), organization_id(uuid), first_name(varchar), last_name(varchar), handle_or_nickname(varchar), email(varchar), phone(varchar), is_primary_contact(boolean), notes(text), created_at(timestamp), occupation(text). **NO address column.**

## Pipeline State
- 36 records: 100% email, 100% occupation, 22% phone (8/36), 0 address (no col)
- Quality pass: 8/36 (22.2%) — need email+phone+occupation
- Throughput history: 547 rows, ALL showing 0 enrichment
- V4Pro balance: -$0.01 (unavailable)
- DeepSeek PII policy blocks all phone lookup
- Ollama Qwen2.5 returns NOT FOUND consistently
- No msv_queue/msv_results/Holehe/Maigret data available
- No alternative phone data sources

## Blockers (Persistent Since Nov 12)
1. V4Pro balance negative/zero — blocks cloud enrichment
2. DeepSeek content policy blocks PII/phone lookup
3. Ollama local models consistently return NOT FOUND for phone enrichment
4. No msv_queue, msv_results, Holehe, or Maigret tables producing data
5. No address column in people_people schema (schema gap)

## Recommendation
Mark remaining 28 records as phone-unavailable permanently, OR wait for V4Pro balance restoration. No working phone enrichment source exists.
