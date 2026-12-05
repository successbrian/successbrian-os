# Oliabo Data Model Reality — verified 2026-09-10

Point-in-time snapshot of the people_unified data model as it actually is (vs. how the SKILL.md "pipeline data" section reads). Re-verify counts before trusting them — they drift daily.

## Exact counts (2026-09-10)

### people.pipelines (campaign membership)
- Total pipeline rows: **13,057,420**
- `pipeline LIKE 'oliabo%'`: **8,376,792**
  - oliabo_zoom 4,933,101 · oliabo_chicago 1,004,937 · oliabo_nashville 950,857 · oliabo_atlanta 921,394 · oliabo_fresno 190,305 · oliabo_zoom_active 189,738 · oliabo_edina 129,837 · oliabo_influencer 56,144 · oliabo-followup 12
- Non-oliabo: trafficstreemz 4,676,420 · real_estate_ga_verified 4,191 · real_estate_lead 17

### Contact wiring (people.pipelines — for oliabo% rows)
- `email_id IS NOT NULL` = **0**
- `phone_id IS NOT NULL` = **0**
- `preferred_contact IS NOT NULL` = **0**
- `forecast_revenue IS NOT NULL` = **0**
- (`ready_close` is a boolean that is non-null=false for all — don't test `IS NOT NULL` on it; it means nothing)

### Person-level contactability (JOIN people.pipelines → people.people on person_id, oliabo%)
- All 8,376,792 pipeline rows match a person in people.people.
- `primary_email` non-empty: **643,639** (7.7%)
- `whatsapp` non-empty: **199,179** (2.4%) — but this column is PHONES, see below.

### campaign_tag (people.people)
- `campaign_tag='oliabo'`: **537**, of which 361 have primary_email, 0 have whatsapp/phone.
- Other oliabo-ish tags: oliabo_edina 5, oliabo_edina_2026-09-09 5, oliabo_edina_event 4.

## The `whatsapp` column is phone numbers (misnamed)

`/home/successbrian/.hermes/profiles/oliabo-nashville/scripts/npi-nashville-crawl.py`:
- `phone = loc_addr.get("telephone_number", "")` (NPI registry field)
- then `INSERT INTO people.people (first_name, last_name, city, state, source, lead_score, occupation, tags, whatsapp, extra_data) VALUES %s` — the phone is written into the **whatsapp** column.

Sample values (all US phones): `615-567-5750`, `808-242-6464`, `615-848-2900`, `843-203-6955`.
Source of those rows: `npi_nashville_Physician Assistant, Medical`.

So "X people with whatsapp" = "X people with a phone number." people.people has NO dedicated `phone` column — `whatsapp` is the de-facto phone field.

## Tagging systems that don't agree

| Signal | Where | Count |
|--------|-------|-------|
| pipeline LIKE 'oliabo%' | people.pipelines.pipeline | 8.38M |
| campaign_tag='oliabo' | people.people.campaign_tag | 537 |
| source='npi_nashville_*' | people.people.source | (the scraper feed) |
| tags=['geo:nashville_25mi'] | people.people.tags | geo, not campaign |

The 537 campaign_tag set is disjoint from the 8.38M pipeline set in practice (the tagged set has 0 phone, the pipeline set has 199K). "Oliabo" is not one coherent concept.

## Query performance gotchas (people_unified)

- `GROUP BY pipeline` over 13M rows with 9 `COUNT(*) FILTER(...)` + `SUM(forecast_revenue)` + `MAX(date_entered)` **exceeds a 120s statement_timeout** under load.
- Fast alternatives (each <8s):
  - size+freshness: `SELECT pipeline, COUNT(*), MAX(created_at) FROM people.pipelines WHERE pipeline LIKE 'oliabo%' GROUP BY pipeline` (uses idx_pipelines_pipeline_created)
  - status mix: `COUNT(*) FILTER (WHERE status='suspect') ...` in one pass — **FILTER is far faster than GROUP BY status** (7s vs 56s)
  - email wiring: `WHERE ... AND email_id IS NOT NULL` (uses idx_pipeline_email) — instant, returns 0
- `phone_id` and `whatsapp` have **no index** — `IS NOT NULL` on them scans 13M/211M rows (131s+). Don't run those unbounded.
- `source ILIKE '%oliabo%'` on people.people (211M rows) forces a full scan — use exact `source='...'` or an indexed column instead.
- `people.people` has NO `phone` column (only `whatsapp` + `primary_email`).

## The actual "is this a prospect" picture

8.38M pipeline names, 7.7% have an email in people.people (but not wired to the pipeline row), ~2.4% have a phone (in the misnamed `whatsapp` column, not wired), 92% have nothing. The pipelines are filled by scrape-all NPI crawls, not by targeted Oliabo ICP selection.
