---
name: organization-enrichment-pipeline
category: enrichment
description: Auto-enrich orgs via SearXNG from Qwen 3.6 companies.
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Organization Enrichment Pipeline

## Purpose
Automatically enrich organization records using SearXNG search results derived from Qwen 3.6 task extractions (person_name, company, city, state). This pipeline seeds targeted searches, processes results, and populates the `people.organizations` table with structured data (website, industry, description, social profiles, news, employee estimates, stock info) without requiring additional external API spend.

## When to Use
- When Qwen 3.6 task processing is healthy (extracting company names from lead text).
- You want to build a self-reinforcing lead enrichment graph using existing infrastructure (SearXNG, PostgreSQL, Hermes daemons).
- No new API keys or paid services are desired; rely on self-hosted SearXNG and free Kilocode models.

## Steps

1. **Seed Searches from Qwen 3.6 Results**
   - Run a script (see `scripts/seed_organization_from_qwen36.py`) that:
     - Queries `people.tasks` for recent completed `qwen3.6_task` rows.
     - Extracts unique, non-null `company` values from `result_data`.
     - For each company, generate 2-4 search variations:
       - Basic name: `"Company Name"`
       - LinkedIn: `"Company Name" site:linkedin.com`
       - News: `"Company Name" news`
       - Crunchbase: `"Company Name" crunchbase`
       - About/Contact: `"Company Name" "about us"` or `"Company Name" contact`
     - Insert each as a row into `searxng_search_queue` with:
       - `deepseek-balance-monitor`: REMOVED 2026-12-05 — the DeepSeek cloud lane no longer exists; enrichment is not DeepSeek-funded and there is no balance gate. Enrichment LLM work runs on Sonic/local.
- `search_type = 'organization'`
       - `priority = 5`
       - `source_group = 'qwen36_org_seed'`
       - `agent_id = 'altair'` (or current profile)
     - Use `ON CONFLICT DO NOTHING` to avoid duplicates.

2. **Process Organization Searches**
   - Ensure `searxng_processor_daemon.py` (or `searxng_processor_v4.py`) handles `search_type = 'organization'`:
     - When popping a queue item, fetch SearXNG results.
     - Store raw JSON in `searxng_raw` (already done).
     - Pass results to an organization enrichment updater function.

3. **Enrich Organization Records**
   - Updater function (to be added to the processor) should:
     - Parse the SearXNG JSON result (array of objects with `url`, `title`, `content`, `score`, etc.).
     - Select the best result (highest score, preferring official domains).
     - Extract or infer:
       - `website`: root domain of the selected URL.
       - `industry`: from snippet/content (e.g., "real estate brokerage", "law firm").
       - `description`: concatenated snippets.
       - `city` / `state`: prefer values from the original Qwen seed; otherwise extract from page.
       - `source`: `'searxng_org_enrich'`.
       - `lead_score`: base score + boosts for having website, LinkedIn, news.
       - `tags`: array like `['real_estate', 'florida', 'linkedin_found']`.
     - Store rich details in `extra_data` (JSONB):
       - `linkedin_url`: if a LinkedIn profile/page found.
       - `news_articles`: list of `{title, url, date}` from news results.
       - `crunchbase_url`: if Crunchbase profile found.
       - `employee_count_estimate`: if found in snippet (e.g., "~50 employees").
       - `stock_ticker` / `exchange`: if ticker symbol detected.
       - `revenue_estimate`: if revenue figures appear.
       - `fortune_500`: boolean if Fortune 500 mentioned.
     - Upsert into `people.organizations`:
       - On conflict (`name`), update fields and `updated_at`.
       - Link to people via `person_tags` (tag = 'employee') or via a new `organization_id` column in `people.people` if desired.

4. **Optional Follow‑Up Enrichment**
   - Run a secondary cron (e.g., hourly) that:
     - Selects organizations missing key `extra_data` fields (e.g., no `linkedin_url`).
     - Seeds additional SearXNG searches for those specific gaps.
   - This keeps the organization graph fresh and deepens intel over time.

5. **Verification & Monitoring**
   - Check `searxng_search_queue` for pending organization seeds.
   - Monitor `searxng_raw` for newly fetched results.
   - Query `people.organizations` to confirm enrichment:
     ```sql
     SELECT name, city, state, industry, extra_data->>'linkedin_url' AS linkedin
     FROM people.organizations
     WHERE updated_at > NOW() - INTERVAL '1 day';
     ```

## Pitfalls & Troubleshooting
- **Duplicate Seeds**: The `ON CONFLICT DO NOTHING` clause prevents duplicate queue items, but ensure a unique constraint exists on `(query, agent_id, submitted_by)` or similar. If not, add one.
- **Processor Ignoring Organization Type**: Verify the searxng processor checks `search_type` and branches accordingly. Add a condition if missing.
- **HTML Parsing Failures**: If the processor expects only person‑search results, it may discard organization data. Ensure the updater is called for `search_type='organization'`.
- **Stale Data**: Regularly VACUUM and ANALYZE `people.organizations` to keep queries fast, especially as the table grows.
- **Qwen Backlog Stalls**: If `qwen3.6_task` pending count stops decreasing, check the Qwen daemon logs for model auth/rate‑limit errors and rotate free models as needed.
- **Vera Org Enrichment Handler** (Sep 2026, verified working): The wildcard workers (3 instances: 5,6,7) handle `vera_org_enrich` tasks using SearXNG + Groq Qwen 3.6. Key integration points:
  - Handler registered as `@register_handler('vera_org_enrich')` in `wildcard_worker.py` with `handle_vera_org_enrich()` function
  - GROQ_API_KEY must be set in `/vibecoder/.env` for Groq Qwen 3.6 access (30 RPM rate limit enforced by `_groq_pacer()`)
  - SearXNG_URL required (http://100.118.196.66:8888); uses `/search` endpoint with `categories=web`
  - Rate-limited: 0.5s delay between SearXNG queries; Groq pacer enforces 30 RPM via token bucket
  - Targets orgs with city+state context; without location, enrichment will be skipped
  - Searches: 4 queries per org (phone/email, website, hiring/careers, industry+location)
  - Fetches top 2 result pages per query for contact extraction (skips FB/LinkedIn)
  - Groq extracts structured JSON: phone, email, website, description, employee_count, hiring_signals, social_profiles, confidence
  - Writes to `people.organizations` (primary_phone, primary_email, website, extra_data with vera_* fields) + `people.org_emails`
  - **Critical fix**: `claim_org_task()` updated to claim BOTH `org_enrich` AND `vera_org_enrich` task types (was only `org_enrich`)
  - **Critical fix**: `extract_contacts_org()` phone regex uses `m.group(0)` not `m.group(1)` (no capture groups in pattern)
  - Seeding: `seed_org_tasks()` seeds both BBB (`org_enrich`) and Vera (`vera_org_enrich`) independently; checks existing pending per type
  - Verified: 11 `vera_org_enrich` tasks completed in ~5 min after fixes deployed
  - Reset stale `org_enrich` tasks via: `UPDATE people.org_tasks SET status='done' WHERE status='in_progress' AND task_type='org_enrich' AND created_at < NOW() - INTERVAL '30 days';` then re-seed with `python3 wildcard_worker.py --seed-only`
- **Stale org_enrich tasks**: 5,782 org_enrich tasks in `in_progress` status from July/August. Reset via direct DB update: `UPDATE people.org_tasks SET status='done' WHERE status='in_progress' AND task_type='org_enrich' AND created_at < NOW() - INTERVAL '30 days';` — then re-seed with `python3 wildcard_worker.py --seed-only`.

## References
- See `references/session-2026-08-29-organization-enrichment.md` for session‑specific notes, error transcripts, and reproduction steps.
- See `templates/searxng_organization_query.yaml` for an example of the seed search structure.
- See `scripts/seed_organization_from_qwen36.py` for the ready‑to‑run seeding script.

## Related Skills
- `searxng-qwen-pipeline`: Base SearXNG + Qwen processing that this skill builds upon.
- `free-llm-routing`: Provides the model‑rotation logic used by the Qwen daemon.
- `msv-enrichment-operations`: For enriching person records once organization links are established.
- `multi-source-enrichment-pipeline`: Parallel enrichment sources for people (FastPeopleSearch, OpenCorporates, etc.).
- `vera-enrich-task-queue-verification`: Vera people enrichment architecture + business enrichment gap analysis. Includes reference to the `vera_org_enrich` handler pattern in wildcard_worker.py.
- `vera-org-enrich-integration`: (NEW) Extends 3× wildcard workers with vera_org_enrich handler. Uses SearXNG + Groq Qwen on org data (name, city, state, website, industry). Extracts phone, email, website, description, employee_count, hiring_signals. Writes to people.organizations + people.org_emails. Configures via /vibecoder/.env GROQ_API_KEY.
- `vera-org-enrich-integration`: (NEW) Extends 3× wildcard workers with vera_org_enrich handler. Uses SearXNG + Groq Qwen on org data (name, city, state, website, industry). Extracts phone, email, website, description, employee_count, hiring_signals. Writes to people.organizations + people.org_emails. Configures via /vibecoder/.env GROQ_API_KEY.

## Business Enrichment Landscape (Sep 2026)

**Three parallel org enrichment pipelines exist:**

| Pipeline | Trigger | Task Table | Workers | Method | Output Table |
|----------|---------|------------|---------|--------|--------------|
| **Qwen3.6→SearXNG** (this skill) | Qwen extracts company from lead text | `searxng_search_queue` (search_type='organization') | `searxng_processor` daemon | SearXNG search → LLM extraction | `people.organizations` |
| **BBB/Google** (wildcard workers) | Orgs missing phone/email + have city+state | `people.org_tasks` (task_type='org_enrich') | 3× `wildcard-worker@5,6,7` | BBB.org scrape → Playwright Google fallback | `people.organizations` + `people.org_emails` |
| **OpenCorporates** (person→org links) | Person tasks completed | `people.tasks` (task_type='opencorporates_lookup') | 1× `opencorporates-enricher@.service` | OpenCorporates API → officer/director extraction | `people.business_affiliations` + `people.organizations` |

**Current Gaps:**
1. **No Vera-style LLM enrichment for businesses** — People Vera uses SearXNG + Groq Qwen 3.6 for deep extraction; orgs only get BBB (phone/website) or Qwen-seeded SearXNG (website/industry/description).
2. **39,106 / 46,247 orgs missing phone** — BBB pipeline is slow (1 claim/cycle/worker) and rate-limited.
3. **5,782 stale `in_progress` org_enrich tasks** from July/August — workers claiming but not completing.

**Recommended: Add `vera_org_enrich` handler to `wildcard_worker.py`**
- Leverages existing 3 wildcard workers
- Uses Vera's SearXNG + Groq Qwen approach on org data (name, city, state, website, industry)
- Targets same `org_enrich` task type
- Extracts: phone, email, website, social, description, employee count, revenue signals
- Writes to `people.organizations` + `people.org_emails`