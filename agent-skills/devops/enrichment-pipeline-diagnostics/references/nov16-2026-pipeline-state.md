# Pipeline State as of Nov 16 2026

## Current State: STALLED
- Zero enrichment tasks in 72h (qwen_task_log last entry: qwen_puller Aug 25)
- Zero people enriched in 72h (enriched_at query returned 0)
- Last enrichment activity: phone-enrich tasks triaged Nov 15 18:11 — no actual enrichment results applied
- V4 Pro balance: FALSE, -$0.01 EXHAUSTED

## People.people Schema (people_unified.people.people)
- Total: 211M+ records (pg_class estimate)
- Enrichment state: None/none=99.1%, full=152K, email_only=135K, msv_only=66K, partial=11K
- Missing: email=210M, phone=211M, occupation=27M, city=1M, state=1.7M
- Enriched with enriched_at: 1.7M total
- Enrichment methods: MSV=1.6M, SearXNG=139K, Maigret=77K, Vera=15K

## Correct Query Patterns
```sql
-- People table
SELECT count(*) FROM people_unified.people.people;

-- Enrichment state distribution (large table, use LIMIT-based sampling if timeout)
SELECT enrichment_state, count(*) FROM (SELECT enrichment_state FROM people_unified.people.people LIMIT 200000) s GROUP BY 1 ORDER BY 2 DESC;

-- Recent enrichment activity
SELECT count(*) FROM people_unified.people.people WHERE enriched_at > now() - interval '24 hours';

-- Enrichment methods
SELECT 
    count(*) filter (where msv_date is not null) as msv_enriched,
    count(*) filter (where maigret_date is not null) as maigret_enriched,
    count(*) filter (where searxng_date is not null) as searxng_enriched,
    count(*) filter (where vera_date is not null) as vera_enriched
FROM people_unified.people.people;

-- Missing fields
SELECT 
    count(*) filter (where primary_email is null) as missing_email,
    count(*) filter (where whatsapp is null) as missing_phone,
    count(*) filter (where occupation is null) as missing_occupation
FROM people_unified.people.people;
```

## Queue Status
- `public.msv_queue`: permission denied for successbrian user
- `public.searxng_search_queue`: 983 done, 39 failed, 0 pending
- `successbrian_os.qwen_task_queue` (ecosystem_central): 4727 total tasks, 3948 cancelled, 475 done, 201 needs_research, 67 needs_brian, 32 escalated, 4 completed
- `people.qwen_task_log`: 103K qwen_puller tasks done, 27K errors (last Aug 28), 57K qwen_puller_zero errors

## Available Models
- Ollama local: qwen2.5:7b (4.7GB), qwen2.5:3b (1.9GB) — both running
- DeepSeek V4 Pro: EXHAUSTED ($-0.01) — use Ollama fallback
- Gemini: available per fleet catalog

## Key Column Corrections
- NO `email` column → use `primary_email`
- NO `phone` column → use `whatsapp`
- NO `deal_score` column → use `lead_score`
- `enrichment_state` uses mixed case: 'None', 'none', 'full', 'email_only', 'msv_only', 'partial'
- `enriched_at` is timestamptz, indexed (idx_people_enriched_at) but only for non-NULL values

## Permission Notes
- `successbrian` user CANNOT query `public.msv_queue` or `public.enrichment_throughput_history` in people_unified
- Use `ecosystem_central.successbrian_os.qwen_task_queue` for task status
- Use `enrichment` database for `enrichment_sessions` (but columns differ: id, session_date, session_type, notes, key_findings, deliverables, next_actions)