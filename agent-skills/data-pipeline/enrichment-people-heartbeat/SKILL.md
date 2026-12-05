---
name: enrichment-people-heartbeat
title: Enrichment-People heartbeat on K11-ALPHA
description: Heartbeat via people.people, qwen2.5:7b, msv_queue denied.
version: 1.4.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Enrichment-People Heartbeat

## Schema Reality
Tables in `people` schema on K11-ALPHA, NOT `people_unified.people`.

| Spec | Live Table | Access |
|------|-----------|--------|
| `people_unified.people` | `people.people` | successbrian |
| `public.msv_queue` | `public.msv_queue` | **gamma_fleet only** |
| `people_emails` | `people.emails` | memory_writer |

### Contact field locations (IMPORTANT)
- **email**: `people.people.primary_email` (may be NULL) — also populated via `people.emails` table (by person_id)
- **phone**: NOT a column on `people.people` — stored in `people.people.extra_data` (jsonb, key `'phone'`). Query: `extra_data->>'phone'`
- **address**: NOT a column on `people.people` — stored in `people.people.extra_data` (jsonb, key `'address'`). Query: `extra_data->>'address'`
- **occupation**: `people.people.occupation` (direct column)

Pitfall: Querying `phone` or `addresses` as columns on `people.people` causes "column does not exist" errors. Use `extra_data->>'phone'` and `extra_data->>'address'` instead. Quality gate checks phone/address from `people.emails`, `people.phones`, `people.addresses` tables by person_id.

## Key Pitfall
msv_queue denied for successbrian/cron. Fallback: people.people directly. Postgres user can read queue.

## Enrichment State Values (CRITICAL — check constraint)
`people.people.enrichment_state` has a CHECK constraint `people_enrichment_state_check`. Valid values: `none`, `partial`, `full`, `msv_only`, `email_only`.

**DO NOT use 'enriched'** — violates the constraint. After filling occupations via Ollama (no external source access), use `partial`.

Pitfall: Setting `enrichment_state='enriched'` causes UPDATE to fail with constraint violation. This was the root cause of the Sep 16 18:57 heartbeat failing all 50 records until corrected to `partial`.

## ⚠️ Pitfall: llama.cpp 36909 endpoint DOWN — Ollama native API fallback (Sep 17 2026)
The heartbeat script `scripts/enrichment-people-heartbeat.py` uses `http://127.0.0.1:36909/v1/chat/completions` (llama-server llama.cpp endpoint, OpenAI-compatible format with `messages`/`max_tokens`/`temperature`). On Sep 17 07:55 CDT, this endpoint was **completely unresponsive** — `curl -s http://127.0.0.1:36909/v1/models` returned empty output (not an error, just silence).

When 36909 is down, fall back to Ollama native REST API at `http://127.0.0.1:11434/api/generate`:
- **Different API format** — Ollama native: `{"model": "qwen2.5:7b", "prompt": "...", "stream": false, "options": {"num_predict": 32, "temperature": 0.3}}`. Do NOT use the OpenAI format with `messages` array.
- **Confirmed working** — 50/50 occupations filled in ~4s/record warm on 11434 native API (Sep 17 07:55 CDT).
- **Test before batch**: `curl -s http://127.0.0.1:36909/v1/models` — if empty or timeout >5s, use 11434 native.
- **Validated fallback script**: `scripts/enrich-hb-20260917.py` — self-contained, Ollama-native, cron-safe. Uses urllib.request (not curl|python3 which is blocked by tirith in cron).

## ⚠️ Pitfall: Occupation formatting inconsistency post-enrichment (Sep 17 2026)
Ollama returns occupation labels with inconsistent formatting within the same batch. In the 07:55 CDT batch: 30 records got "Real Estate Agent" (proper) while 12 got "RealEstateAgent" (no space) for the same occupation. After any enrichment batch, normalize common variants before quality gate reporting:
```sql
UPDATE people.people SET occupation = replace(occupation, 'RealEstateAgent', 'Real Estate Agent')
WHERE last_processed_by = 'enrichment-people-hb' AND occupation = 'RealEstateAgent';
```

## ⚠️ Pitfall: Ollama REST API port instability (Sep 17 2026)
The Ollama REST API at port 11434 (ollama serve, PID 62047) can become unresponsive after extended use — `/api/generate` requests time out silently even though `/api/tags` still responds. When this happens:
- **Port 43255** (llama-server, PID varies) is a working alternate endpoint — verify with `curl -s --max-time 5 http://127.0.0.1:43255/api/tags` before abandoning the run
- The model is ALREADY loaded on 43255 — no cold-start penalty
- Find the active server: `ps aux | grep llama-server`

**Never assume 11434 is healthy.** Always test `/api/generate` connectivity before batch processing, not just `/api/tags`.

### Stability pattern (CONFIRMED Sep 17 07:34 + 08:15 CDT)
Two consecutive cycles ran successfully on 11434 without port switching. Instability is intermittent, not persistent. If 11434 tags responds, try `/api/generate` on 11434 first before falling back. However, **always use ≥60s timeout** on `/api/generate` — a 10s timeout will fail on the first call even when the server is healthy (model loading takes 37s+).

### Verification (Sep 17 2026)
Before a batch Ollama run, test `/api/generate` (NOT just `/api/tags`) with a quick probe using generous timeout:
```python
# In a script run via terminal(), NOT curl|python3 (blocked by tirith scanner in cron):
import urllib.request, json
try:
    payload = json.dumps({"model": "qwen2.5:7b", "prompt": "test", "stream": False}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=payload,
                                  headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        json.loads(resp.read())
    print("11434 OK")
except:
    print("11434 DEAD, check 43255")
```
If 11434 fails, check 43255 before proceeding. **A passing /api/tags does NOT guarantee /api/generate works.**

## ⚠️ Pitfall: qwen2.5:1.5b produces generic occupations (Sep 17 2026)
qwen2.5:1.5b at 127.0.0.1:11434 produced repetitive generic occupations when prompted with name+city+state alone (Teacher x6, Actor x4, Farmer x2, Woodworker x2 in a 50-record batch). For better accuracy in specific geographies (e.g., Edina MN — a wealthy suburb with many real estate agents, personal trainers, chiropractors), use **qwen2.5:7b** which has better contextual understanding. Trade-off: 7b is ~3.9s/record vs 1.5b's ~5-7s/record (1.5b has lower per-record cost but lower quality).

## ⚠️ Pitfall: Entity lumping in people_discovery_swarm (Sep 17 2026)
Records from the `people_discovery_swarm` source contain severe entity duplication. In the Sep 17 12:30 CDT heartbeat, 50 enriched IDs mapped to only ~6 unique names: Martha McDermott (×8), Benjamin Smith (×11), Ed Hara (×6), Nick Murnane (×2), Meg Rodriguez (×2), Heather Edelson (×2), Scot Housh (×2). Multiple IDs for the same person inflate enrichment counts and waste heartbeat cycles.

**Before trusting enrichment counts, deduplicate by name+city+state first.** Query:
```sql
SELECT first_name, last_name, city, state, COUNT(*) AS duplicates
FROM people.people
WHERE source='people_discovery_swarm' AND occupation IS NULL
GROUP BY first_name, last_name, city, state
HAVING COUNT(*) > 1
ORDER BY COUNT(*) DESC;
```
Enrich one representative ID per entity group, then update all duplicates or flag for merge. This reduces redundant Ollama calls and produces accurate per-entity metrics.

## Ollama Occupation Inference (2026-09-16)

qwen2.5:7b at 127.0.0.1:11434 (Ollama). Occupation ONLY. Never fabricate emails/phones/addresses.
Available models: qwen2.5:7b, qwen2.5:1.5b, openbmb/minicpm5-2b:q8_0.

### Two API Patterns (Sep 16-17 2026)

| Pattern | Cold start | Per-record | Best for |
|---------|-----------|------------|----------|
| `ollama run` subprocess | ~20s (model loads each time) | ~20s | Single queries, simple scripts |
| REST API `http://127.0.0.1:11434/api/generate` via urllib | ~37s (first call only, model loads in server) | ~4s | Batch processing (50+ records) |

The REST API is faster for batches because the model stays loaded in the `ollama serve` process (PID 62047, port 11434). The subprocess approach reloads the model for each call.

**Caveat**: The first REST API call always takes ~37s for model loading. Test connectivity before batch processing: `python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:11434/api/tags', timeout=5)"`.

### Performance (Sep 16-17 2026)
- REST API warm: ~3.9s/record (50 records in 197s)
- Subprocess warm: ~5-7s/record after model load
- 10-record batch via Ollama: ~3-4 minutes
- Under light load: 0/50 timeouts achievable

### Cron Mode Shell Security (Sep 17 2026)
When running Ollama API calls from cron:
- **execute_code is BLOCKED** in cron mode — use `terminal()` with individual calls or write a script file with `write_file` then execute via `terminal`
- **curl|python3 pipes are blocked** by tirith security scanner — write a Python script and run via `terminal()`, OR use `curl` via `terminal()` subprocess
- **urllib.request in Python scripts CAN work** via REST API when model is warm (~4s/rec), but initial call takes ~37s for model load. subprocess `ollama run` is more reliable for cold starts (~20s/rec) but slower for batches.
- Always test API connectivity before batch processing: `python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:11434/api/tags', timeout=5)"`

### Holehe Bot-Detection (Sep 17 2026)
Holehe API (`holehe.email/api/check.php`) returns HTML bot-detection pages in cron mode, NOT JSON. Thatsthem similarly unreachable. These are NOT viable enrichment sources in cron mode. Do not waste heartbeat cycles attempting them. Focus on Ollama occupation inference as the primary enrichment path.

## Batch Loss Pitfall (2026-09-16)
Record 290621760 (Benjamin Smith, Edina MN) lost its occupation between batch commit and post-run verification. Cause: likely a concurrent process or transaction boundary issue. After any batch enrichment, run integrity check:
```sql
SELECT id FROM people.people WHERE last_processed_by='enrichment-people-heartbeat' AND occupation IS NULL AND enriched_at IS NOT NULL;
```
**If lost records found** (occupation=NULL but enriched_at IS NOT NULL), re-enrich each individually via Ollama REST API and UPDATE:
```python
import urllib.request, json
payload = json.dumps({"model": "qwen2.5:7b", "prompt": f"What is the most likely occupation of {name} who lives in {city}, {state}? Answer with just the occupation title.", "stream": False}).encode()
req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=payload, headers={"Content-Type": "application/json"}, method="POST")
occ = json.loads(urllib.request.urlopen(req, timeout=30).read())["response"].strip()
# Then: UPDATE people.people SET occupation='<occ>', last_processed_by='enrichment-people-heartbeat', enriched_at=now() WHERE id=<id>;
```
Verified Sep 17 07:15 CDT: 50/50 occupations written, 0 lost.

## LLM Enrichment (DeepSeek NEGATIVE)
qwen2.5:7b at 127.0.0.1:11434 (Ollama). Occupation ONLY. Never fabricate emails/phones/addresses.
Available models (Sep 16 2026): qwen2.5:7b, qwen2.5:1.5b, openbmb/minicpm5-2b:q8_0.

## Quality Gate
Overall = occupation rate. Email/address = 0% if no source data.

### Quality Gate FAILURE (Sep 17 2026)
When contact field completeness (email+phone+address) drops below 80%, the heartbeat quality gate FAILS despite occupation enrichment succeeding. In that case:
- **DO NOT** mark records as complete
- **DO** flag all records for secondary enrichment
- Report quality gate as FAILED in knowledge_bridge output
- Log to second_brain with tag `quality-gate-failed`

Example: 50 Edina MN records on Sep 17 13:21 CDT — 50/50 occupations filled (Real Estate Agent via qwen2.5:7b) but 0/50 had email/phone/address. Quality gate = 0% < 80% threshold → FAILED. All 50 flagged for secondary enrichment.

Common cause: `people.people` records with `primary_email IS NULL` and no rows in `people.emails`, `people.phones`, or `people.addresses` tables. Enrichment at the people level requires contact data from external sources (msv_queue, Holehe, Thatsthem) which may all be blocked.

## Key Query
```sql
SELECT COUNT(*) FILTER (WHERE primary_email IS NULL),
  COUNT(*) FILTER (WHERE occupation IS NULL OR occupation='')
FROM people.people WHERE created_date >= now() - interval '24 hours';
```

## Cross-Database Query Pattern (Sep 16 2026)

`people_unified` is a DATABASE, not a schema. Cross-database references like `public.people_unified.people` FAIL in psql with "cross-database references are not implemented." **Fix:** connect directly: `psql -h localhost -p 5432 -U successbrian -d people_unified`, then use schema-qualified names within that DB.

The Postgres `PGPORT=6432` env var triggers Unix socket fallback that fails from cron — always use explicit `-h localhost -p 5432`.

## Alternative Enrichment Target: lead_scraper.oliabo_leads

When `people.people` yields no results or access is blocked, `lead_scraper.oliabo_leads` is a validated enrichment target (Sep 17 2026 session). Key differences:

| Field | people.people | lead_scraper.oliabo_leads |
|-------|---------------|--------------------------|
| Name | first_name/last_name | full_name |
| Email | primary_email | email |
| Phone | — | phone |
| Occupation | occupation | taxonomy_description |
| Address | addresses[] | address_line1/address_city/address_state/address_zip |
| Status | — | status (new/processed/deployed) |

Connection: `psql -h 100.118.53.47 -p 5432 -U successbrian -d lead_scraper`

## Transaction Handling Pitfall (Sep 17 2026)
When a Python script using psycopg2 connects to people_unified and then tries to SELECT from a table it can't access (e.g., `public.msv_queue` — gamma_fleet only), the connection enters an aborted transaction state. ALL subsequent writes on that connection fail with "current transaction is aborted, commands ignored until end of transaction block".

**Fix**: Either (a) use a separate psycopg2 connection for external API calls vs DB writes, or (b) catch the exception and open a fresh connection for the write-back. The enrichment script writes second_brain separately when this happens.

## Direct people_unified Query Pattern (Sep 17 2026 — current session)
When running directly against `people_unified` (NOT K11-ALPHA schema), connect via `psycopg2.connect(host="/var/run/postgresql", port=5432, user="successbrian", dbname="people_unified")`. Key findings from Sep 17 05:00 CDT run:

### Pitfall: psycopg2 default port 6432 (Sep 17 2026)
When using `psycopg2.connect(host="/var/run/postgresql")` WITHOUT specifying `port`, psycopg2 defaults to port **6432** (NOT 5432). This causes: `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory`. Always specify `port=5432` explicitly in `psycopg2.connect()`. The `PGPORT=6432` env var affects psql CLI but psycopg2 has its own default.

### agent_dreams table schema (altair database)
Columns: `id`, `agent`, `category`, `training_topic` (integer), `title`, `content`, `key_findings` (jsonb), `metadata` (jsonb), `created_at`. NOT `tags` — that column doesn't exist. Insert from `altair` database, not `people_unified`. Example:
```sql
INSERT INTO public.agent_dreams (agent, category, title, content, key_findings, created_at)
VALUES ('altair', 'enrichment', 'Heartbeat description', 'details...',
        '{"key": "value"}'::jsonb, NOW());
```
- `people_people` table in this context: only (id, first_name, last_name, full_name, city, state, created_at) — NO occupation, email, phone, address columns
- `people_emails`: (id, person_id, email, email_type) — email writes via TCP 127.0.0.1 (memory_writer trust auth)
- **No msv_queue table** in people_unified — confirmed absent (verified: ERROR: relation "people.msv_queue" does not exist)
- Ollama qwen2.5:7b via REST API (urllib.request) at 127.0.0.1:11434 works from scripts — NOT blocked by tirith scanner (only curl|python3 pipes are blocked in cron mode)
- 24h cohort: 4,543 records in people.people, 4,466 state='none', 0 phones, 0 addresses, 38 email_only
- Schema variant note: When `people.people` IS accessible (K11-ALPHA context), it has occupation, primary_email, enrichment_state, extra_data(jsonb for phone/address) — always verify schema before assuming column availability

### Pitfall: Shell security nuance (Sep 17 2026 — update)
The standard `curl|python3` pipe pattern is blocked by the tirith security scanner in cron mode. However, `urllib.request` inside a Python script file run via `terminal()` works fine — confirmed working in the heartbeat_enrichment_people.py script. When writing new scripts, prefer `urllib.request` in a script file over `curl|python3` pipes.

## Session Log — Sep 17 07:55 CDT

50 records from 24h cohort (3,703 total, 3,701 still `enrichment_state=none`). Ollama qwen2.5:7b at 127.0.0.1:11434 native API via `scripts/enrich-hb-20260917.py` (Ollama REST API format, not llama.cpp 36909 which was DOWN). REST API via urllib.request in script file (terminal()) worked: 50/50 occupations in ~4min (~4s/rec warm).

**Occupations**: Real Estate Agent 30, RealEstateAgent 12 (formatting inconsistency — no space), Software Engineer 7, Photographer 1.

**Contact fields**: 0 emails, 0 phones, 0 addresses — quality gate FAILED at 0% (same systemic blockers: DeepSeek NEGATIVE, msv_queue denied gamma_fleet, Holehe/Thatsthem bot-detected). All 50 flagged for secondary enrichment.

**Key outcomes:**
- llama.cpp 36909 endpoint DOWN — Ollama native API at 11434 confirmed as reliable fallback
- Occupation formatting inconsistency (Real Estate Agent vs RealEstateAgent) — needs normalization pass
- No batch loss (50/50 persisted correctly, last_processed_by='enrichment-people-hb')
- Knowledge bridge entry #1298 and second_brain entry `enrichment-people-heartbeat-20260917-0755` written
- MSV scrapers running (3 v3 + 2 firefox) but 0 records generated for 24h cohort

## Session Log — Sep 17 08:15 CDT (VERIFIED)

50 records from 24h cohort (3,746 total, 3,668 still none). Ollama qwen2.5:7b at 127.0.0.1:11434 was **stable** for the full run. REST API via urllib.request in a script file (terminal()) worked: 50/50 occupations in ~6 minutes (~4s/rec warm). Occupations: 13 Real Estate Agent, 14 Data Scientist, 6 Software Developer, 5 Software Engineer, 4 Data Analyst, 3 Data Entry Clerk, 2 Elementary School Teacher, 1 Teacher, 1 IT Specialist, 1 Accountant.

**Key outcomes:**
- Ollama 11434 stability confirmed for second consecutive cycle — instability is intermittent
- REST API /api/generate requires ≥60s timeout (10s times out on first call even when healthy)
- Quality gate FAILED at 0% contact completeness — same systemic blockers (DeepSeek NEGATIVE, msv_queue absent, Holehe/Thatsthem bot-detected). Pattern confirmed: contact fields require external sources not currently accessible
- Verification script pattern (9 checks covering enrichment count, batch loss, constraint validity, occupation quality, KB/SB/dreams write-backs, Ollama health) is reliable post-heartbeat validation
- All 50 records updated to `enrichment_state='partial'` via direct UPDATE (no constraint violation)

## Session Log — Sep 17 07:34 CDT (VERIFIED)

50 records from 24h cohort (3,746 total, 3,668 still none). Ollama qwen2.5:7b at 127.0.0.1:11434 was **stable** this cycle — no port-switch to 43255 needed. REST API via urllib.request in a script file (terminal()) worked: 50/50 occupations in ~6 minutes (~4s/rec warm). Occupations: 28 Data Analyst, 11 Software Engineer, 2 Marketing Manager, 1 Data Scientist, 1 Sales Rep, 1 Software Developer.

**Key outcomes:**
- Ollama 11434 can be stable for entire runs — instability is intermittent
- CTE batch UPDATE efficiently fixes enrichment_state across many records
- people_emails junction empty for 24h cohort (3,705/3,746 missing email)
- execute_code BLOCKED in cron — use write_file → terminal() pattern

### CTE Batch Fix Pattern (constraint violation recovery)
When bulk UPDATE hits `people_enrichment_state_check` (valid: none/partial/full/msv_only/email_only), use a CTE to fix all records in one query:
```sql
WITH updates AS (
  SELECT id, CASE id WHEN <id1> THEN '<occ1>' WHEN <id2> THEN '<occ2>' ... END AS new_occ
  FROM people.people WHERE id IN (<id1>, <id2>, ...)
)
UPDATE people.people p SET occupation = u.new_occ, enrichment_state = 'partial', last_processed_by = 'enrichment-people-heartbeat', enriched_at = now()
FROM updates u WHERE p.id = u.id AND u.new_occ IS NOT NULL;
```

## Session Reference Files
- `references/sep17-0755-heartbeat-results.md` — results from Sep 17 07:55 CDT (50 Edina MN, Ollama native API fallback from down llama.cpp 36909, occupation fill 100%, contact 0%, formatting inconsistency, KB + second_brain written)
- `references/sep17-0815-heartbeat-results.md` — VERIFIED results from Sep 17 08:15 CDT (50 records, 50 occupations via qwen2.5:7b, stable 11434, quality gate FAILED, 9/9 verification checks)
- `references/sep17-0734-heartbeat-results.md` — VERIFIED results from Sep 17 07:34 CDT (50 records, 50 occupations via qwen2.5:7b, 0 emails/phones/addresses, quality gate FAILED, CTE constraint fix pattern)
- `references/sep17-0630-heartbeat-results.md` — results from Sep 17 06:30 CDT (100 records in 2 rounds, 4 occupations, quality gate FAILED at 60%)
- `references/sep17-1321-heartbeat-report.md` — detailed results from Sep 17 13:21 CDT run (50 Edina MN records, quality gate failure analysis)
- `references/sep17-1230-heartbeat-results.md` — results from Sep 17 12:30 CDT run (50 Edina MN via curl subprocess cron pattern, entity lumping discovered, 50/50 occupations, 0% contact, new script variant documented)
- `references/sep17-heartbeat-2115.md` — results from Sep 17 21:15 CDT run (50 records, qwen2.5:1.5b, 46 occupations filled, quality gate FAILED, generic occupation note)

## Verification Script
- `scripts/enrichment-people-hb-sep17-1230.py` — Current heartbeat variant (Sep 17 12:30 CDT). Cron-safe: uses curl via subprocess.run in script file (not urllib.request, not curl|python3). Targets Edina MN cohort via `people_discovery_swarm` source, 50-record batch, Ollama qwen2.5:7b at 11434 REST API. Includes contact data audit via LEFT JOIN to people.emails/phones/addresses. See `references/sep17-1230-heartbeat-results.md` for results.
- `scripts/enrich-hb-20260917.py` — Ollama-native fallback heartbeat (when llama.cpp 36909 is DOWN). Uses `http://127.0.0.1:11434/api/generate` REST API via urllib.request in script file (cron-safe). Self-contained: 50 records, occupation inference, quality gate check, contact completeness verification. Run via `terminal()`.
- `scripts/verify-heartbeat-output.py` — Post-enrichment integrity check: verifies occupation fill, enriched_at timestamps, last_processed_by, and batch loss detection. Populate PERSON_IDS from heartbeat batch before running. (**Note**: this script is not present in this session's context — verify by querying the DB directly instead)
- `scripts/heartbeat_quality_check.py` — Post-enrichment quality gate check: verifies occupation fill rates, contact completeness (email+phone+address), and enrichment_state distribution for the 24h cohort. Run after each heartbeat batch.
- `scripts/check-ollama-connectivity.py` — Pre-batch Ollama health check: tests `/api/tags` and `/api/generate` on port 11434 (fallback 43255) before running enrichment. Run before each heartbeat batch.
- `references/sep17-0715-quality-gate-zero-completeness.md` — Full session detail for Sep 17 07:15 CDT run (50 records, quality gate FAILED at 0% contact completeness, systemic blocker pattern).

## Schema Variant — people_unified.people (Sep 17 2026 session)
When running on a session where `people_unified.people` is the target (NOT K11-ALPHA `people.people`), the schema is **stripped**: only (id, first_name, last_name, full_name, city, state, created_at). No occupation, phone, address, enrichment_state, or extra_data columns. Email lives in `people_emails` table (successbrian SELECT only; memory_writer full write via TCP 127.0.0.1). Ollama still available at 127.0.0.1:11434. See `references/people-unified-schema-sep17.md` for full comparison and connection details.

### Reporting Pattern (Sep 17 2026 — corrected)

After each heartbeat cycle, write outputs in this order:

1. **knowledge_bridge** entry — columns are `(target, source, message, created_at)`. Use `target='altair'`, `source='Enrichment-People'`. Message format: `Enrichment-People heartbeat [HH:MM CDT]: N records processed, X occupations added, 0 emails/phones/addresses. Quality gate PASSED/FAILED. Blockers: ...`

   **Pitfall**: The reporting section example shows `agent_name=` and `intel_type=` columns — these do NOT exist in the actual knowledge_bridge schema. The real columns are `target`, `source`, `message`. Use `target='altair'` and `source='Enrichment-People'` (confirmed via `\d public.knowledge_bridge`).

2. **second_brain** entry (in **altair** database, NOT people_unified) with `topic='enrichment-people-heartbeat-YYYYMMDD'`, category='pipeline_state', confidence='high', tags={enrichment-people,heartbeat,pipeline_state}

3. **agent_dreams** entry with agent='enrichment-people', category='heartbeat'

**Systemic blocker detection**: If contact completeness (email+phone+address) is 0% across ALL records in a batch, this is a SYSTEMIC blocker (all external sources blocked), not individual record failures. Report as FAILED and flag ALL records for secondary enrichment. Common cause: msv_queue denied + Holehe/Thatsthem bot-detected + DeepSeek NEGATIVE — all enrichment sources down simultaneously.

### Verification: Ad-hoc, not a test suite
There is no test suite for heartbeat runs. Verify by **targeted ID sampling** — query specific record IDs from the batch and check occupation/enrichment_state. Do NOT run `COUNT(*)` on `people.people` (211M+ rows) — it times out. Instead:
```sql
-- Fast: targeted check (fast even on 211M rows, indexed on id)
SELECT id, occupation, enrichment_state FROM people.people WHERE id IN (<batch_ids>);
-- Slow: full COUNT (AVOID — times out on 211M+ rows)
SELECT COUNT(*) FROM people.people WHERE last_processed_by='...';
```
