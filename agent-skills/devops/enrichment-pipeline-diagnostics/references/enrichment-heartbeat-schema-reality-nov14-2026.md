# Enrichment People Heartbeat — Schema Reality (Nov 14 2026)

## Confirmed at ~01:22-01:42 CDT, cron heartbeat run

### `public.people_people` (ecosystem_central)
- **36 total rows**
- **11 columns**: person_id, organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation
- **NO address column** — quality gate is email+phone+occupation only
- **0 missing email** (100%)
- **0 missing occupation** (100%)
- **28 missing phone** (78%)
- **8 fully complete** (22.2% quality pass rate)
- **No new records in last 24h**

### Write routing (CRITICAL)
- `public.enrichment_throughput_history` in **people_unified** → **INSERT permission DENIED**
- Write target is `ecosystem_central.successbrian_os.enrichment_throughput_history`
- KB and second_brain writes go to **people_unified.public**
- Always test INSERT with a single row before bulk operations

### Model routing
- GPU balance: **false** (-$0.01 USD) — V4 Pro unavailable
- Ollama on `127.0.0.1:11434` available with `qwen2.5:7b` and `qwen2.5:3b`
- Ollama functional but **~20s/req** — viable for single lookups, not bulk
- Enrichment via Ollama risks hallucinated phone numbers — skip for bulk

### qwen_task_queue (ecosystem_central.successbrian_os)
- 0 pending, 67 needs_brian, 32 escalated, 188 needs_research
- Queue depth: 0 (no work queued)
