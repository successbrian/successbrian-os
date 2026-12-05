# Pipeline Stall State — 565+ Consecutive Zero-Enrichment

**Last verified:** 2026-11-17 07:30 CDT
**Status:** CRITICAL — pipeline completely stalled

## Current State (Nov 17 2026)

- **V4 Pro balance:** -$0.01 USD (available=false) — blocks cloud enrichment
- **Ollama qwen2.5:7b:** Available but cannot infer phone numbers, hallucinates fake emails
- **msv_queue:** Permission denied for successbrian user — cannot check queue depth
- **New people records in 24h:** 0
- **Heartbeats:** 565+ consecutive zero-enrichment
- **Quality pass rate:** 22.2% (stale from 36-record Edina batch, not current)

## People Lake Breakdown (211M+ total)

| State | Count |
|-------|-------|
| none | 1,630,630 |
| full | 152,416 |
| email_only | 135,262 |
| msv_only | 65,917 |
| partial | 11,331 |
| (unassigned) | 209,344,506 |

## MSV Workers Running (22 total)

- wildcard-worker@1 through @12 (BBB enrichment/pricing)
- wildcard-worker@BBB
- wildcard-worker@pricing
- verified-msv-scraper@1 through @8
- All active in systemctl but producing no usable output

## Blockers (all must be resolved to resume)

1. **V4 Pro top-up required** — negative balance blocks cloud model
2. **msv_queue access** — successbrian user has no permission; workers run but output not accessible
3. **Holehe/Thatsthem** — returning empty for directory leads
4. **Ollama phone inference** — qwen2.5:7b returns NOT_FOUND for all tested records
5. **No email inference path** — Ollama hallucinates fake emails (word@email.com pattern)

## Throughput Logging

Insert into `successbrian_os.enrichment_throughput_history` (ecosystem_central DB):
- Column: `checked_at`
- Source: 'enrichment-people-heartbeat'
- Schema: checked_at, records_enriched, emails_added, phones_added, addresses_canonicalized, quality_pass_rate, missing_email, missing_phone, missing_address, missing_occupation, queue_depth, blockers, source

## Second Brain Write-Back

Written to `altair.second_brain` on 2026-11-17:
- Topic: enrichment-pipeline-stalled
- Category: system_state
- Confidence: high
- Expiry: 2026-11-30
