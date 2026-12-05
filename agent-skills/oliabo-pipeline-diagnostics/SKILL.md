---
name: oliabo-pipeline-diagnostics
title: Oliabo Pipeline Diagnostics
description: Diagnose oliabo pipeline status, enrichment, stalled leads.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Oliabo Pipeline Diagnostics

Use when diagnosing any oliabo pipeline (drjerryzoom, edina, healthprofs, etc.) — especially when reporting daily status, checking enrichment throughput, or investigating stalled leads.

## Step 1: Schema Discovery (ALWAYS FIRST)

Never assume table/column names. Verify live schema before querying:

```
psql -h localhost -U successbrian -d people_unified -t -A -c \
  "SELECT column_name FROM information_schema.columns WHERE table_name='oliabo_leads' AND table_schema='public' ORDER BY ordinal_position;"
```

Common column pitfalls:
- `discovered_at` NOT `created_at` in `oliabo_leads`
- `pipeline_counters` may lack `updated_at` — check actual columns first
- `enrichment_throughput_history` — permission denied for non-admin users
- Table may use different schema prefix — always verify with `\dt public.*`

## Step 2: Query Lead Counts by Status

```
psql -h localhost -U successbrian -d people_unified -t -A -c \
  "SELECT status, count(*) as cnt FROM oliabo_leads GROUP BY status ORDER BY cnt DESC;"
```

```
psql -h localhost -U successbrian -d people_unified -t -A -c \
  "SELECT count(*) as last_24h, count(*) FILTER (WHERE discovered_at > now() - interval '7 days') as last_7d, count(*) FILTER (WHERE discovered_at > now() - interval '30 days') as last_30d FROM oliabo_leads;"
```

## Step 3: Check Enrichment & Quality

```
psql -h localhost -U successbrian -d people_unified -t -A -c \
  "SELECT source, count(*) as cnt FROM oliabo_leads GROUP BY source ORDER BY cnt DESC;"
```

```
psql -h localhost -U successbrian -d people_unified -t -A -c \
  "SELECT count(*) FILTER (WHERE quality_score > 0) as scored, count(*) FILTER (WHERE quality_score >= 70) as high_score, count(*) FILTER (WHERE quality_score IS NULL OR quality_score = 0) as unscored FROM oliabo_leads;"
```

## Step 4: Check for Pipeline Table Existence

If reporting on a named pipeline (e.g., drjerryzoom), verify the pipeline table exists:

```
psql -h localhost -U successbrian -d people_unified -t -A -c \
  "SELECT tablename FROM pg_tables WHERE schemaname='public' AND tablename ILIKE '%<pipeline_name>%';"
```

## Step 5: Write Back (second_brain + knowledge_bridge)

For knowledge_bridge inserts with multi-word string values, use SQL file to avoid shell quoting:

```python
write_file("/tmp/kb_insert.sql", "INSERT INTO public.knowledge_bridge (source_agent, target_agent, message, urgency, created_at) VALUES ('<source>', '<target>', '<message>', '<urgency>', now());")
terminal("psql -h localhost -U successbrian -d ecosystem_central -f /tmp/kb_insert.sql")
```

Same pattern for second_brain inserts.

> **SCHEMA WARNING (2026-11-27 VERIFIED)**:
> - `public.knowledge_bridge` columns differ BY DATABASE: `ecosystem_central.knowledge_bridge` uses `source_agent`, `target_agent`, `message`, `urgency`, `created_at`. `people_unified.knowledge_bridge` uses `agent_name`, `intel_type`, `severity`, `title`, `summary`, `full_report`, `processed_at` (NO `source_agent`/`target_agent`). Always `\d` before INSERT.
> - `altair.second_brain` EXISTS in `ecosystem_central` database. `public.second_brain` does NOT exist. Use `altair.second_brain` for writes.
> - `ecosystem_central.public.people_people` — 36 records, email 100%, occupation 100%, 78% missing phone. Columns: person_id, first_name, last_name, handle_or_nickname, email, phone, occupation, notes, created_at. NO address column. This is the DIRECTORY/people directory, NOT the main people table. Phone enrichment blocked — no external phone enrichment sources (Holehe returns social registrations not phones, Thatsthem/MSV scraper have no phone data for these leads, V4 Pro unavailable). Only 8/36 records fully complete (email+phone+occupation).
> - `people_unified.people` EXISTS as the PRIMARY people table — 211M records. Has columns: id, first_name, last_name, source, sources, city, state, country, whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags, deceased, birthdate, extra_data, created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain, interests, last_processed_by, enriched_at, relationship_to_deceased, vera_date, vera_result, enrichment_state, msv_source, msv_enriched_at, msv_confidence.
> - `people_unified.people.emails` — child table: id, person_id, email, email_type, holehe_status, source, created_at, send_order, planned_send_date, send_count, last_sent_at, last_campaign, validation_status, validation_note, validation_suggested_fix, cadence_state, open_rate, total_sends, total_opens.
> - `people_unified.people.phones` — child table: id, person_id, phone, phone_type, last_tried, created_at, source.
> - `people_unified.people.addresses` — child table: id, person_id, street, city, state, zip, country, address_type, created_at.
> - NO `people.occupations` table exists — occupation is a column on `people.people`.
> - Enrichment pipeline blocked when V4 Pro exhausted: check `successbrian_os.v4pro_balance_history` via `psql -h localhost -U successbrian -d ecosystem_central -t -A -c "SELECT available, usd FROM successbrian_os.v4pro_balance_history ORDER BY checked_at DESC LIMIT 1;"` If available=false, route to local/free models.

> **OLIABO LEADS TABLES (verified 2026-11-06)**:
> - `people_unified.lead` — PRIMARY oliabo leads table. Columns: `id` (integer PK), `full_name`, `phone`, `email`, `city`, `state`, `pipeline`, `source`, `source_url`, `status`, `score`, `notes`, `created_at`, `updated_at`. 1,420 records, 100% email+phone coverage. Status: 'new' (stalled), 'outreach_triggered'.
> - `public.leads` in `ecosystem_central` — 12,129 leads stuck at status='new' since Oct 31. No movement.
> - `people_unified.oliabo_edina_leads` — exists but contact_info column not found; schema may differ.
> - `oliabo_leads` table referenced in this skill may be legacy — always verify with `\dt public.*` first.
>
> **OLIABO_LEADS COLUMNS (verified 2026-11-02)**:
> - `msv_addresses` is TEXT type (not array) — check with `msv_addresses != ''` NOT `msv_addresses != '{}'::text[]`
> - No `address` column exists — use `msv_addresses`
> - `enriched_at` timestamp records when enrichment ran (often NULL for unprocessed leads)
> - `last_processed_by` tracks which worker last touched the lead (many NULL = unprocessed)
> - No contact_attempted/followup fields exist — leads have no outreach tracking
>
> **SQL QUOTING (2026-11-02)**: Complex SQL with quotes fails via `psql -c`. Always write to file and use `psql -f` pattern.

> **SECOND_BRAIN COLUMN FIX (2026-11-02)**: `public.second_brain` uses `created_at` NOT `confirmed_at`. The skill template shows `confirmed_at` which throws ERROR. Use `created_at` for all ORDER BY and SELECT clauses.

> **OLIABO_PIPELINES TABLE (verified 2026-11-23)**: 
> - `ecosystem_central.oliabo_pipelines` is SEPARATE from `oliabo_leads` in `people_unified`
> - Columns: id (integer PK), lead_id, sponsor_account_id, enrolled_by_user_id, relationship_type, product_sku, monthly_price, autoship_status, enrolled_at, pipeline_stage, notes, created_at, updated_at
> - `pipeline_stage` values: `closed_won`, etc. — NOT `stage` or `status`
> - As of Nov 23 2026: 10 records total, ALL 10 in `closed_won` from Sep 1 2026 — 83 days stale
> - For daily reports, query this table for closing pipeline data, NOT `oliabo_leads`
> - `public.lead_stages` and `public.lead_stage_history` exist but are EMPTY — do NOT use for pipeline status

## Daily Report Template

1. Campaign status: total leads, emails sent, replies, bounces
2. Enrichment throughput: enriched count, quality pass rate
3. Blockers: API failures, permission errors, queue status
4. Pipeline health: leads by stage, conversion rates
5. Training needs: what to adjust
6. Next 24h focus: specific targets

Keep under 300 words, plain text, one section per item.