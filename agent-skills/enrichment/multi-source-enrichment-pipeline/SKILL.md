---
name: multi-source-enrichment-pipeline
category: enrichment
description: Add parallel enrichment sources sharing task queue.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Multi-Source Enrichment Pipeline

## Purpose
A reusable pattern for adding new enrichment sources (FastPeopleSearch, OpenCorporates, Voter Registration, SEC EDGAR, etc.) that run as independent workers, claim tasks from the shared `people.tasks` table, and write results via the common `_update_people_enrichment` helper. This keeps all enrichment streams consistent and avoids duplicating database logic.

## When to Use
- Adding a new enrichment provider that returns name/address/phone/email/relatives data.
- You want the new source to run in parallel with MSV, Holehe, Vera, Maigret.
- You need to seed tasks, monitor throughput, and verify output without custom schema changes.

## Core Pattern

### 1. Scraper Script Structure
Every new source gets a script under `/home/people_enricher/scrapers/<source>/<source>_scraper.py` with:
- Config via environment variables (API keys, delays, batch sizes).
- `get_dsn()` / `get_conn()` using PgBouncer (port 6432).
- Import `_update_people_enrichment` and `_write_emails` from `msv_scraper`.
- `fetch_person_record(person_id, first, last)` → normalized dict.
- Main loop: claim tasks (`FOR UPDATE SKIP LOCKED`), fetch, normalize, persist, mark done.

### 2. Systemd Service Template
Copy `/etc/systemd/system/people-enricher@.service` → `<source>-enricher@.service`:
- Set `ExecStart` to the new scraper.
- Add source-specific `Environment=` vars (API keys, delays, batch size).
- Run multiple instances: `systemctl start <source>-enricher@{1..N}`.

### 3. Task Type & Seeding
- Use a unique `task_type` (e.g., `fastpeoplesearch_lookup`).
- Seed with a one-off INSERT that avoids duplicates:
```sql
INSERT INTO people.tasks (person_id, task_type, status, priority, notes, source_group)
SELECT id, '<task_type>', 'pending', 50,
       jsonb_build_object('first_name', first_name, 'last_name', last_name),
       '<source>_seed'
FROM   people.people
WHERE  first_name IS NOT NULL
  AND  last_name IS NOT NULL
  AND  trim(first_name) <> ''
  AND  trim(last_name) <> ''
  AND  NOT EXISTS (
        SELECT 1 FROM people.tasks
        WHERE task_type = '<task_type>'
          AND status IN ('pending','processing','done')
          AND (prompt_data->>'first_name') = people.people.first_name
          AND (prompt_data->>'last_name') = people.people.last_name
       )
LIMIT <N>;
```

### 4. Verification Query
```sql
SELECT task_type, status, count(*)
FROM people.tasks
WHERE task_type IN ('fastpeoplesearch_lookup','opencorporates_lookup','voterreg_lookup')
GROUP BY task_type, status;
```

## Sources Added This Session

| Source | Workers | Task Type | Key Env Vars | Notes |
|--------|---------|-----------|--------------|-------|
| FastPeopleSearch | 1 | `fastpeoplesearch_lookup` | `FASTPEOPLESEARCH_API_KEY`, `FPS_REQUEST_DELAY`, `FPS_BATCH_SIZE` | Needs API key; writes phones/emails/addresses/relatives. |
| OpenCorporates | 1 | `opencorporates_lookup` | `OPENCORPORATES_API_KEY`, `OC_REQUEST_DELAY`, `OC_BATCH_SIZE` | Writes person enrichment + `people.business_affiliations`. |
| Voter Registration | 1 | `voterreg_lookup` | `VOTERREG_STATES`, `VR_REQUEST_DELAY`, `VR_BATCH_SIZE` | Framework only; state fetchers need implementing (FOIA/paid). |
| SEC EDGAR | 0 (stub) | `secedgar_lookup` | `EDGAR_USER_AGENT`, `EDGAR_REQUEST_DELAY` | No direct person-search API; needs bulk download or 3rd-party index. |

## Organization (Business) Enrichment — Separate Pipeline (Sep 2026)

**Business enrichment does NOT use the `people.tasks` table.** It uses a separate pipeline:

| Component | Task Table | Task Type | Workers | Method |
|-----------|------------|-----------|---------|--------|
| BBB/Google Org Enrichment | `people.org_tasks` | `org_enrich` | 3× `wildcard-worker@5,6,7` | BBB.org scrape (curl + preloaded JSON) → Playwright Google fallback |
| OpenCorporates (person→org links) | `people.tasks` | `opencorporates_lookup` | 1× `opencorporates-enricher@.service` | Writes to `people.business_affiliations` |
| Organization SearXNG Enrichment | `searxng_search_queue` | `organization` | `searxng_processor` daemon | SearXNG search → LLM extraction → `people.organizations` |

**Key Differences from Person Enrichment:**
- Separate tables: `people.org_tasks` + `people.organizations` (not `people.tasks` + `people.people`)
- No terminal state column like `vera_result` — tasks can be re-seeded
- Seeding logic: orgs with `status='lead'`, missing phone/email, have city+state
- Current gap: 39,106 / 46,247 orgs missing phone; 5,782 stale `in_progress` tasks

**To Add Vera-Style LLM Enrichment for Businesses:**
1. Add `vera_org_enrich` handler to `wildcard_worker.py` (recommended) or create `vera_org_enricher.py`
2. Use Vera's SearXNG + Groq Qwen extraction on org data (name, city, state, website, industry)
3. Target same `org_enrich` task type so existing 3 wildcard workers process it
4. Extract: phone, email, website, social, description, employee count, revenue signals
5. Write to `people.organizations` (primary_phone, primary_email, website, extra_data) + `people.org_emails`

## Pitfalls & Fixes
- **Missing helper imports**: The MSV scraper only exports `_write_emails` and `_update_people_enrichment` (no `_write_phones`, `_write_addresses`, `_seed_relatives`). Import only what exists; call `_update_people_enrichment` for everything else.
- **API key not set**: Workers start but return no data. Add keys to `/vibecoder/.env` and restart.
- **Rate limits**: Respect `Retry-After` headers; use exponential backoff with jitter.
- **Duplicate tasks**: The seeding `NOT EXISTS` check prevents re-seeding, but also add a unique index on `(task_type, prompt_data)` if duplicate prompts are a concern.
- **Voter Registration access**: Most states require FOIA requests or paid aggregator access. The current framework logs warnings and returns empty until fetchers are implemented.

## Scaling Checklist
- [ ] Add API keys to `/vibecoder/.env`
- [ ] Increase worker count: `systemctl start <source>-enricher@{2..N}`
- [ ] Monitor task completion rate hourly
- [ ] Verify enrichment quality: `SELECT msv_result, count(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '1 day' GROUP BY msv_result;`

## Related Skills
- `enricher-script-maintenance`: For fixing/updating the shared helpers and cleanup jobs.
- `organization-enrichment-pipeline`: For org-level enrichment (companies, officers).
- `msv-enrichment-operations`: For the primary MSV enrichment workflow.

## Version
1.0 — Created 2026-09-05 from session adding FastPeopleSearch, OpenCorporates, Voter Registration, and SEC EDGAR stub.