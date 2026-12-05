---
name: enrichment-pipeline-management
category: data-pipeline
description: |
  Class-level framework for enrichment pipelines on K11-ALPHA.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

## When to Use
- Clean garbage or low-quality names from `people.people` (NULL, blank, single-character, numeric, or known junk strings like `unknown`, `null`, `n/a`, `none`, `test`, `sample`, `placeholder`).
- Seed pending tasks (`people.tasks`) for a new enrichment source before running workers.
- Run a bulk enrichment from a dataset (e.g., CMS NPI monthly file) and map results to existing people records.
- Standardise the enrichment pipeline across MSV, Vera, Holehe, and any new sources being added to the system.
- Extract people/company entities from news feeds (daily_brief_news) and queue for enrichment via the Vera News Intelligence pipeline.

## News Intelligence Pipeline (Vera News Intelligence)

The Vera News Intelligence pipeline (`/home/successbrian/scripts/vera_news_intelligence_run.py`) is a news-driven enrichment workflow that:

1. **Reads** from `public.daily_brief_news` (currently ~2,110 rows, ~225 in the last 26h)
2. **Extracts** entities using conservative pattern matching (not LLM)
3. **Verifies** via SearXNG search (may be unreachable)
4. **Inserts** into `people.people` and `people.organizations`
5. **Queues** for Vera enrichment in `people.tasks` and `people.org_tasks`
6. **Reports** to `altair.knowledge_bridge`

### Key Learnings
- **Financial news bias (UPDATED Sep 18)**: The `daily_brief_news` feed composition shifted dramatically — now ~85% `stock_investing`, ~12% `crypto`, ~4% `ai` (was 58/31/11 on Sep 17). This makes false-positive entity extraction even worse. Pattern matching with curated EXCLUDE_TERMS is even more critical.
- **Pattern matching > LLM**: When Groq API key is invalid or Ollama is slow, pattern matching with curated `EXCLUDE_TERMS` produces reliable results (~154 entities from 225 articles).
- **EXCLUDE_TERMS is critical**: Generic phrases like `good choice`, `new plan`, `protecting retirement`, `investor day` must be excluded to avoid false positives.
- **Substring matching for generic phrases**: Use substring matching for generic phrase exclusion, not exact match, to catch phrases embedded in longer strings.
- **Idempotency**: Use `INSERT ... ON CONFLICT DO NOTHING` and check for existing records to avoid duplicates (Wickes Group plc duplicate handled gracefully).
- **SearXNG fallback**: If SearXNG is unreachable, continue with pattern matching only and mark verification as incomplete.
- **Verification**: After running, always verify counts in `people.people`, `people.organizations`, and `people.tasks`.
- **Post-run quality check**: After every Vera News Intelligence run, run `scripts/verify-news-entity-quality.py` to flag false-positive entity extraction. A healthy run should yield <30% garbage first names from financial headlines. See `references/vera-news-quality-sep17.md` for diagnostic criteria, `references/vera-news-quality-sep18.md` for Sep 18 audit, `references/vera-news-quality-sep19.md` for Sep 19 audit, and `references/vera-news-intelligence.md` for the full implementation details and known limitations.

See `references/vera-news-intelligence.md` for the full implementation details and known limitations.

## Steps

### 1. Database Cleanup (garbage name removal)
Run the following SQL in a loop to delete person records with invalid names. The loop runs in small batches (10 000 rows at a time) to avoid table locks.

```sql
DO $$
DECLARE
    v_count INTEGER;
BEGIN
    LOOP
        DELETE FROM people.people
        WHERE (first_name IS NULL
               OR trim(first_name) = ''
               OR last_name IS NULL
               OR trim(last_name) = ''
               OR length(trim(first_name)) < 2
               OR length(trim(last_name)) < 2
               OR trim(first_name) ~ '\d'
               OR trim(last_name) ~ '\d'
               OR trim(first_name) !~ '^[A-Za-z ]+$'
               OR trim(last_name) !~ '^[A-Za-z ]+$'
               OR lower(trim(first_name)) IN ('unknown','null','n/a','none','test','sample','placeholder')
               OR lower(trim(last_name)) IN ('unknown','null','n/a','none','test','sample','placeholder'))
        LIMIT 10000
        RETURNING 1 INTO v_count;
        EXIT WHEN v_count IS NULL;
    END LOOP;
    RAISE NOTICE 'Finished cleaning bad names';
END $$;
```

### 2. Seed Task Queue for a New Enrichment Source
Insert pending tasks for people who lack data from the new source. Adjust the `task_type`, `source_group`, and `LIMIT` as needed.

```sql
INSERT INTO people.tasks (person_id, task_type, status, priority, notes, source_group)
SELECT id, '<source>_lookup', 'pending', 50,
       jsonb_build_object('first_name', first_name, 'last_name', last_name),
       '<source>_seed'
FROM   people.people
WHERE  msv_result IS NULL
  AND  first_name IS NOT NULL
  AND  last_name IS NOT NULL
  AND  trim(first_name) <> ''
  AND  trim(last_name) <> ''
  AND  NOT EXISTS (
        SELECT 1 FROM people.tasks
        WHERE task_type = '<source>_lookup'
          AND status IN ('pending','processing','done')
          AND (prompt_data->>'first_name') = people.people.first_name
          AND (prompt_data->>'last_name') = people.people.last_name
       )
LIMIT 5000;
```

### 3. Run Bulk Enrichment
Each enrichment source (NPI, MSV, OpenCorporates, etc.) follows the same pattern:
1. Download or fetch the data source.
2. Build a name‑index from `people.people` – map lower‑cased, trimmed first/last name → `[person_ids]`.
3. Stream the source data, match by name, and for each match call `_update_people_enrichment(conn, person_id, phones, emails, addresses, relatives, raw_json)`.
4. Commit in batches (e.g., every 10 000 matches) to avoid WAL pressure.
5. Verify results with a quick `count(*)` query.

**Worker Pattern for Real-time Scrapers (MSV, Holehe, Vera, etc.):**
- Use Playwright with stealth plugin to bypass Cloudflare/challenge pages
- Launch ONE browser instance per worker batch (not per task)
- Create a new context per batch to avoid IP bans
- Use RealDictCursor for safe column access by name
- Handle prompt_data flexibly (can be JSONB object or plain text)
- Process tasks in batches with FOR UPDATE SKIP LOCKED for safe worker distribution
- Implement retry logic with exponential back-off for transient failures
- Properly close browser/context/connection in finally blocks

### 4. Verify Enrichment Results
After any enrichment run, check the impact:

```sql
SELECT
  count(*) AS total_people,
  count(primary_email) AS with_primary_email,
  round(100.0 * count(primary_email) / count(*), 2) AS pct_with_primary_email
FROM people.people;
```

and

```sql
SELECT task_type, status, count(*)
FROM people.tasks
WHERE task_type ILIKE '<source>_%'
GROUP BY task_type, status;
```

### User Preference (Important)
- **Plain language over code**: When describing steps or reporting results, use plain sentences and avoid code blocks unless the user explicitly requests them. The user has indicated frustration with verbose code dumps and prefers simple, direct language.
- **Database‑first approach**: Prefer SQL‑based cleanup and verification over script‑only approaches, since the PostgreSQL server is the authoritative source for person data.
- **Tool Preference**: Use n8n + PostgreSQL for workflow orchestration, state sharing, and queue routing. Do NOT use Redis or Baserow. All future designs should use n8n + PostgreSQL instead of Redis for health monitoring state sharing, search instance routing, queue management, and workflow automation.
- **Session learnings belong in skills**: When a session produces useful patterns, fixes, or workflows, update the relevant skill with those learnings rather than creating one‑off memories. This keeps the skill library current and prevents repeating the same work.
- **SQL‑level filter caution**: When a SQL regex filter causes syntax errors or unexpected behavior (e.g., broken escaping of `\\\\.com$` patterns), removing the filter and relying on the existing Python‑level validation (is_bad_email()) is a valid approach. The Python function already has comprehensive free-email detection via FREE_EMAIL_RE regex, junk-domain lists, role-account rejection, and name/email join‑error detection. Report SQL filter failures and switch to Python validation rather than debugging regex escaping in production queries.
- **Session learnings (Sep 2026)**: See references/sep7-2026-enrichment-pipeline-learnings.md for NULL occupation prevention, Vera backlog status, and DeepSeek balance hard-stop documentation.
- **Enrichment-People heartbeat (Sep 2026)**: See references/enrichment-people-heartbeat-2026-09-16.md for the 30-min heartbeat pattern: people.people schema discovery (primary_email NOT email, no phone column, 211M rows), free model fallback (Ollama qwen2.5:7b for name→occupation, NEVER fabricate emails), DeepSeek negative hard stop, MSV queue permission boundaries, second-brain schema gap fallback.
- **Enrichment-People heartbeat 01:47 CDT (Sep 16)**: See references/sep16-2026-enrichment-heartbeat-0147.md for: Ollama infrastructure shift (port 36909 llama-server with sha256 model name via /v1/chat/completions OpenAI-compatible endpoint, NOT port 11434 /api/generate), PSQL permission pattern (memory_writer can't write to altair.second_brain — use successbrian user for writes), 50 occupations filled (Real Estate Agent x33, Data Scientist x10, Data Analyst x7), quality gate flagging contact fields for secondary enrichment when DeepSeek hard stop blocks email/phone/address.
- **Enrichment-People heartbeat 22:35 CDT (Sep 16)**: See references/sep16-2026-enrichment-heartbeat-2235.md for: 20 occupations filled via qwen2.5:7b, 0 emails/phones/addresses (no source data), schema reality check (people.people NOT people_unified.people), msv_queue denied for successbrian, second-brain tables in altair DB NOT people_unified DB, permission-map.md and live-schema.md support files in enrichment-people-heartbeat skill.
- **Zero enrichment throughput (Sep 14 2026)**: Zero throughput ≠ no data recorded. Raw data can be growing while enrichment stalls. Diagnostic: check BOTH sides — raw recording tables (oliabo_leads, oliabo_edina_leads, people_discovery, outreach.queue) AND enrichment conversion (last_processed_by, status transitions, phone/email completeness). On Sep 14: oliabo_leads 1.08M records with 601K emails and 519K phones, but 1.06M records in "new" status with empty last_processed_by; outreach.queue 31K pending vs 1K sent; all 36 scrapers healthy but oliabo_leads hadn't grown in 3 days. See references/sep14-2026-enrichment-diagnosis.md.
- **DeepSeek balance nuance (Sep 14 2026)**: DeepSeek negative balance is expected UNLESS actively blocking enrichment workers. If throughput=0 AND DeepSeek balance<0, that IS a blocker — log it and request top-up at platform.deepseek.com/account.
- **ecosystem_central as primary enrichment target (Sep 14 2026)**: Do NOT assume enrichment data lives only in people_unified. ecosystem_central contains lead_scraper.oliabo_leads (1.08M records, 601K emails, 519K phones), lead_scraper.oliabo_edina_leads (415K), outreach.queue (32,850), altair.msv_spotchecks (scraper health). Pre-flight for enrichment assessment: check growth on oliabo_leads → check phone/email completeness → check status distribution → check outreach.send rate → check msv_spotchecks for scraper health. See references/sep14-2026-enrichment-diagnosis.md.
- **Session learning (Sep 11 2026) — NPI Nashville phone routing fix**: Legacy crawlers inserted phones into `people.people.whatsapp` instead of `people.phones`, leaving 0/951K pipeline rows with `phone_id`. Fix: script corrected; 16,674 phones migrated; 37,535 pipeline rows linked; `whatsapp` cleared. Always use `people.phones`, never the legacy `whatsapp` column. See references/npi-phone-routing-fix-2026-09-11.md.
- **Phone migration ordering**: When migrating legacy phone data: (1) Insert into `people.phones` with proper `person_id` FK, (2) UPDATE `people.pipelines SET phone_id FROM people.phones`, (3) `SET whatsapp = NULL` only after verification. Skipping step 2 makes phones unfindable through pipeline joins.
- **Session learnings (Sep 9 2026 morning dream)**: DeepSeek negative balance hard-stop halts all enrichment; occupation NOT NULL default 'unknown' required at ingestion to prevent routing failures; cross-agent two-layer cron bug (scheduler dead + wrong table query) blocks all lead flow; Mastodon federated search works for niche verticals (EVOO) — replicate to legal/medspa/HVAC; Vera backlog 1,155 email-less Oliabo leads is top revenue unblock.
- **Session learning (Sep 10 2026 morning dream) — measure validated people, not queue volume**: the overnight cohort produced 8,378 raw names, 721 people with any contact, 703 with contact + occupation, but 0 defensibly qualified contacts; MSV lookup's 98.9% finder hit rate landed candidates with zero validated emails, while Holehe's 93.4% task rate is valid-first biased and rate-limited. Vera, Thatsthem, verified-MSV, and generic enrich had zero completions. Adopt an immutable raw→contact→validated→sent→delivered→open→reply→booking→revenue cohort funnel, report distinct people separately from rows, and treat finder, validator, and sender hit rates as separate SLOs. A large pending queue or high append count is not pipeline success. See references/sep10-2026-conversion-funnel-learning.md.
- **Session learning (Sep 11 2026 morning dream) — discovery rows are not enriched social profiles**: a broad live check found 3,815 `people.social_profiles` rows across 2,307 people in 24h, but zero had URL, handle, bio, or `last_scraped`; the night audit's “zero profiles” wording was too absolute even though usable social enrichment was still zero. Query raw platform aliases and report distinct people, completeness, and freshness separately. Holehe's 55,515 blocked tasks and repeated rate-limit requeues are a throughput blocker even while its process is alive. See references/sep11-2026-social-discovery-vs-enrichment.md.
- **Identity resolution — never key people on name alone (Sep 9 2026).** Bulk import / one-off scripts that match `people.people` by first+last name only lump distinct same-name people together: `people.addresses` held 824,310 real people collapsed into 38,827 person rows (21×), e.g. one `fec_donor` "AMY ROY" with 249 addresses across 40 states. Resolve/create identity on name + city + state (+ zip), route every scraper and import through one shared resolver, and forbid name-only `LIMIT 1` matching. Also: `msv_date` write-count is a DISCOVERY metric, not enrichment — measure % of people with ≥1 email/phone/canonical address instead of raw write volume. See `references/identity-resolution-and-completeness-2026-09-09.md`.
- **Autonomous action over permission-seeking**: The user prefers proactive fixes. When you identify a clear problem (e.g., slow query, missing index, stalled workers), fix it first and report the result. Don't ask "should I?" for obvious improvements.
- **Advisor vs Commander Distinction**: Gemini Pro and other advisors are junior advisors—they suggest options and answer questions, but NEVER give commands or instructions that should be followed without explicit user approval. Treating advisor suggestions as action items is a critical error. Always wait for explicit user direction before making significant changes (especially resource-heavy ones like model pulls).
- **Resource Awareness**: K11 Alpha is often taxed and cannot handle additional AI inference workloads. Do not pull or run local AI models without verifying system capacity and getting explicit user permission. Defer local AI testing until we have better systems in place.
- **Pipeline thinking applies beyond people enrichment**: The same patterns of discovery → enrichment → scoring → reporting used for people enrichment (MSV, Vera, etc.) can be applied to other domains like company prospecting. Key adaptations include:
    * Discovery: Use public sources (job boards, news, social media) instead of existing person records
    * Enrichment: Estimate structured data (employee count, revenue, funding) using heuristics or light scraping
    * Scoring: Combine domain-specific signals (AI-need, growth signals) with target-fit criteria (size, revenue, location)
    * Reporting: Generate prioritized lists with signal explanations for actionable outreach

- **Market marker ingestion reference**: See references/2026-09-08-market-marker-ingestion.md for recent ingestion results and pipeline pattern.
### Session verification: See references/session-verification-sep8-2026.md for session-specific verification steps and outcomes from Sep 8 2026.

**Heartbeat verification**: After each enrichment-people heartbeat cycle, run `scripts/verify-enrichment-heartbeat.py` to confirm second_brain entries, knowledge_bridge broadcasts, and occupation labels were written correctly. Uses live DB queries — no stale data.

### PgBouncer Enforcement — Sep 2026
**Problem**: PgBouncer running on port 6432 (pool_size=20/user, max_db_connections=100) but bypassed by most applications connecting directly to PostgreSQL port 5432. This negated all connection limits and caused load spikes from stuck EXPLAIN ANALYZE queries running 16+ hours.

**Root causes found**:
- `msv_scraper_firefox.py`: DB_DSN hardcoded as `host=127.0.0.1` (default port 5432)
- `msv_worker.py`: used `psql -h /var/run/postgresql` (Unix socket → port 5432)
- `people_discovery_swarm.py`: hardcoded `port: 5432`
- `successbrian-svc`: hardcoded `port=5432`
- `aggregator.py`: `host: localhost` (defaults to 5432)
- Systemd services: PGPORT not set, defaulting to 5432
- Config drift: kilo-auto/free kept reappearing after service restarts

**Fix pattern (applied this session)**:
1. **Update all scraper DB_DSN**: Change `host=127.0.0.1 port=5432` → `host=127.0.0.1 port=6432 dbname=<db> user=<user>` in every scraper script (msv_scraper_v3.py, msv_scraper_firefox.py, verified_msv_scraper.py, people_enricher.py, enrichment-worker.py, aggregator.py, successbrian-svc)
2. **Update systemd service files**: Add `PGPORT=6432 PGHOST=127.0.0.1` to ExecEnvironment of all enrichment/gateway services (msv-scraper@, msv-worker@, verified-msv-scraper@, vera-worker, enrichment-worker, people-enricher, gemini_enrichment_worker, successbrian-svc)
3. **PostgreSQL-level restriction** (optional but recommended): REVOKE CONNECT ON DATABASE from PUBLIC to prevent any new direct connections
4. **Restart all affected services**: Kill and restart via systemd to pick up the new PGPORT

**Verification**: After fixes, PgBouncer clients increase (49+), direct 5432 connections drop to transient/cron-only, and load stabilizes. PgBouncer servers should match client count (35-49 range).

**Session learning (Sep 12 2026)**: See references/pgbouncer-enforcement-2026-09-12.md for full detail. Also: sbos_autonomous_executor.py rewritten with TKT-task prioritization; PostgreSQL trigger auto-resolves altair.issues when linked successbrian_os.tasks status='completed' (verified 15/15 TKT issues resolved).

### ⚠️ Pitfall: Financial news produces false-positive "people" (Sep 17-19 2026) — FIX APPLIED
The Vera News Intelligence pipeline has repeatedly extracted garbage people entities from financial headlines. The root cause is systemic: `daily_brief_news` is ~85-87% `stock_investing`, and financial headlines like "[Capitalized] [Capitalized]" match the entity extraction regex but are NOT people or companies.

**Sep 17**: 14/15 inserted people were garbage headline fragments (7% quality)
**Sep 18**: 14/15 inserted people were garbage headline fragments (7% quality)
**Sep 19**: 15/15 inserted people were garbage headline fragments (0% quality). Names: It Avoidable, But Growth Remains, Great Potential, If The Upcoming, Normal In The, Strong Buy, Yet Shallow, Analyst Targets Assume, Missile Budget That, Law Yet, Plenty Of Cash, At The Wrong, Are Better Dividend, Bets Barring, Antero Resources.

**FIX APPLIED (Sep 19 2026)** — Two changes to `vera_news_intelligence_run.py`:
1. **Expanded EXCLUDE_TERMS** from ~65 to 100+ terms: added 30+ financial jargon phrases (growth hits, win the, buy it, analyst call, step back, strong buy, yet shallow, plenty of cash, cautious, chain issues, same multiple, setup decides, different ways, first treatment, sanfilippo, etc.) and 5 single-word financial first names (growth, record, historic, analyst, pace).
2. **Added FIRST_NAME_GARBAGE quality gate** in `looks_like_person()`: rejects first names that are common English function words unlikely to be real names (but, yet, if, it, at, are, law, the, and, for, on, in, up, down, not, just, their, don, this, also, then, than, with, from, into, onto, all, still, since, what, that, these, those, there).

**Quality gate tested**: 14/15 garbage names now caught, 0/5 real names falsely rejected (93% catch rate, 0% false positive).

**Sep 19 cleanup**: 15 garbage records (IDs 290744377-290744391) and 15 associated tasks deleted. 3 companies kept for Vera enrichment verification (NEXT plc, Acuity Inc, Kromek Group plc — all have wrong website data, low confidence). KB critical alert posted (#15344).

**Before running the pipeline**, verify entity quality with `scripts/verify-news-entity-quality.py` (now deployed at `/home/successbrian/scripts/verify-news-entity-quality.py`). A healthy run should yield <30% garbage first names. If >50% are headline fragments, stop and expand EXCLUDE_TERMS before re-running. See `references/vera-news-quality-sep17.md` for diagnostic criteria, `references/vera-news-quality-sep18.md` for Sep 18 entity audit, `references/vera-news-quality-sep19.md` for Sep 19 audit, and `references/vera-news-intelligence.md` for the full implementation details and known limitations.

**Ongoing**: Financial jargon evolves with news cycles. Periodically audit garbage names and add new patterns to EXCLUDE_TERMS. The FIRST_NAME_GARBAGE gate catches function-word false positives that phrase-level EXCLUDE_TERMS miss.

### ⚠️ Pitfall: KB schema mismatch in post_knowledge_bridge (Sep 18 2026 — context-dependent)
The pipeline's `post_knowledge_bridge()` function in `vera_news_intelligence_run.py` inserts into `altair.knowledge_bridge` with columns `(sender, target, subject, body, urgency)`. This schema matches `ecosystem_central.altair.knowledge_bridge` correctly (verified Sep 19 2026 — insert succeeded). HOWEVER, if the pipeline ever connects to a different database where `knowledge_bridge` uses the older `(id, target, source, message, created_at)` schema, the insert will fail silently. Always verify the target table schema before relying on auto-post. For reporting to KB, insert into `(sender, target, subject, body, urgency)` when targeting `ecosystem_central.altair.knowledge_bridge`. See `references/vera-news-quality-sep18.md` for the Sep 18 manual KB post and entity audit.

### ⚠️ Pitfall: Ollama occupation inference unreliable from name+location alone (Sep 16 2026)
Ollama qwen2.5:7b consistently returns "Unknown" for occupation when given only first_name, last_name, city, state, and msv_phones/msv_addresses. In a 10-record test (Sep 16 15:46 CDT), **10/10 returned Unknown** even with msv_data context included in the prompt. The model needs richer signals: company names from websites, NPI data, campaign tags, msv_result snippets, role indicators (e.g., "RN", "CPA", "Director"), or organizational affiliation.

**When to flag**: If >50% of a batch returns Unknown after 3+ different prompt formulations, the batch needs alternative enrichment (SearXNG context lookup, web extraction for employer/affiliation) rather than re-running Ollama with the same approach. Occupation inference via Ollama alone is a best-effort label — treat results as probabilistic and verify before relying on them for routing decisions.

**Performance**: Ollama inference is ~15-20s/record on CPU (cold), ~8s when warm. Plan cycle timing accordingly. A 50-record batch takes ~12-15 minutes; a 10-record test takes ~3-4 minutes.

### ⚠️ Pitfall: DeepSeek balance drifts — never hardcode (Sep 16 2026)
DeepSeek balance figures in SOUL.md, agent dreams, and memory can become stale within hours. On Sep 16 2026: SOUL.md reported POSITIVE ($48.70 topped up at 03:05 CDT), while earlier heartbeat entries reported NEGATIVE (-$0.35 from Sep 4-8 data). Both were "correct" at different times. **Never hardcode a DeepSeek balance in any document.** Balance figures are historical only — the DeepSeek lane was removed 2026-12-05; do not consult the DeepSeek API. A stale negative balance can cause unnecessary fallback cascades when the account is actually funded.

### ⚠️ Pitfall: Subprocess arg list corruption during DB host/port changes (Sep 15 2026)
When editing `subprocess.run()` calls in worker scripts to change DB connection parameters (e.g., `psql -h oldhost` → `psql -h 127.0.0.1 -p 6432`), NEVER merge arguments into a single string. The correct format is a list of individual strings: `["psql", "-h", "127.0.0.1", "-p", "6432", ...]`. The broken format `["psql -h 127.0.0.1 -p 6432 ..."]` (single unterminated string) causes `SyntaxError: unterminated string literal` and makes ALL worker instances crash-loop with exit code 1. **Diagnostic**: when ALL workers of a type crash simultaneously, check script syntax FIRST (`python3 -c "import py_compile; py_compile.compile('<script>', doraise=True)"`) before investigating service config. This exact bug took down all 3 `msv-worker@1/2/3` services on Sep 15 — see `references/msv-worker-syntaxerror-crashloop-2026-09-15.md`.

### ⚠️ Pitfall: prompt_data JSON column returns string, not dict (Sep 19, 2026)
When PostgreSQL JSON/text columns (e.g., `prompt_data` in `people.tasks`) are read via psycopg2 with a regular cursor (not `JsonAdapter` or `jsonb`-aware columns), values come back as **JSON-encoded strings**, not Python dicts. Code calling `prompt.get("first_name")` crashes with `AttributeError: 'str' object has no attribute 'get'`.

**Confirmed crash**: All 3 `fastpeoplesearch` workers at `/home/people_enricher/scrapers/fastpeoplesearch/fastpeoplesearch_scraper.py` were in a crash loop (22:30–22:33 CDT) on exactly this bug at line 168. The column `prompt_data` contained `{"first_name": "..."}` as a string, not a dict.

**Fix** (applied): Add an explicit type guard before dict access:
```python
prompt = row["prompt_data"] or {}
if isinstance(prompt, str):
    prompt = json.loads(prompt)
first = prompt.get("first_name", "")
```

**Diagnostic**: When ALL workers of a scraper type crash simultaneously with `AttributeError: 'str' object has no attribute 'get'`, check whether the DB column type is `TEXT`/`VARCHAR` with JSON content rather than `JSONB`. psycopg2 does NOT auto-parse JSON strings from TEXT columns — you must `json.loads()` them.

**Scope**: Any script reading JSON data from PostgreSQL `TEXT`, `VARCHAR`, or `JSON` (not `JSONB`) columns must handle string-vs-dict conversion. `JSONB` columns return native Python dicts via psycopg2's type adapter; `JSON`/`TEXT` columns return strings.

### SQL-Level Filter Issues & Python Validation — Sep 2026
See references/sql-python-validation-sep2026.md for documentation of the SQL FREE_EMAIL_FILTER regex escaping bug, the fix (removing the filter and relying on Python-level is_bad_email() validation), and the comprehensive Python free-email detection capabilities.

### NPI Phone Routing Fix — Sep 11 2026
See references/npi-phone-routing-fix-2026-09-11.md for the fix to legacy NPI crawlers that inserted phones into `people.people.whatsapp` instead of `people.phones`, and the 37,535 pipeline phone_id links that were repaired.

### Intelligence Learning Loop Integration (Sep 2026)
The session produced a daily knowledge gathering system and an adaptive learning loop that:
- Collects crypto, forex, investing, business, AI, and other intelligence via RSS feeds at 01:00 daily (low-load slot).
- Stores findings in `public.intel_items` with relevance/novelty/actionability scores.
- Analyzes learning gaps to categorize what we know, learned, don't understand, and need to know.
- Generates research questions from gaps and performs web search extraction to deepen understanding.
- Stores unanswerable questions in `public.gemini_questions` for Gemini Pro review.
- Pushes new/updated intel items and Gemini questions to AnythingLLM for browsing and semantic search.
- Includes verification scripts and error handling for robust operation.
See references/session-learning-loop-integration-sep8-2026.md for detailed implementation and verification steps.

### MSV Skip Rules (2026-09-05 Session)

**Core insight from session 2026-09-05:** Since MSV only provides email and phone data, records that already have either should be skipped to avoid wasted scrapes:

```sql
UPDATE people.people p
SET msv_task_score = CASE 
    -- Skip if already has ANY contact info (email or phone)
    WHEN p.email IS NOT NULL AND p.email != '' THEN 00
    WHEN p.phone IS NOT NULL AND p.phone != '' THEN 00
    -- High priority: core MSV states + good name length
    WHEN p.state IN ('MN','WI','ND','SD') 
         AND LENGTH(p.last_name) >= 4 
         AND LENGTH(p.first_name) BETWEEN 3 AND 15
    THEN 80 + (RANDOM() * 20)::INT
    -- Lower priority otherwise
    ELSE 1 + (RANDOM() * 40)::INT
END
WHERE p.msv_task_score = 0 AND p.msv_status = 'not_attempted';

**2,750-record queue with 2-hour refresh:**
- Score in main `people.people` table (80-99 = queue-ready)
- Queue feeder pulls top 2,750 scored records every 2 hours
- After MSV completes, set score to 00 (done)

### 3-Layer Task Queue Pattern (MSV Optimization - 2026-09-05)

When real-time scraping workers stall on large task tables, deploy a **dedicated fast queue** with a feeder/collector pattern:

### Architecture
``` 
Source Tables (msv_queue: 41K pending, people.tasks: 10M rows)
         │
         ▼ 
    FEEDER (every 2 hours) ──► msv_task_queue (2,750 records, fully indexed)
         │                              │
         │                              ▼
         │                    4 OPTIMIZED WORKERS (claim in 2ms)
         │                              │
         │                              ▼
         ◄────────────────── COLLECTOR (every 5 min)
```

### Key Principles
1. **Separate concerns**: Large source tables ≠ fast worker queues. Keep the worker queue small (2,750) and fully indexed.
2. **Feeder isolates complexity**: Feeder handles source selection, priority merging, deduplication. Workers just claim and process.
3. **Collector handles persistence**: Workers write results to queue; collector handles DB writes, n8n, source status updates.
4. **Auto-healing built-in**: Stale claims auto-released (>4h), failed tasks tracked, maintenance cleans archives daily.

### Feeder Logic (every 2 hours)
```python
# Fill to TARGET_QUEUE_SIZE (2750) from best source first
# Source priority: msv_queue (41K pending) → people.tasks (fallback)
# ON CONFLICT (person_id, source) DO NOTHING prevents dupes
```

### Worker Claim Query (2ms with partial index)
```sql
WITH claimed AS (
    UPDATE msv_task_queue
    SET status = 'claimed', claimed_at = NOW(), worker_id = $1
    WHERE id IN (
        SELECT id FROM msv_task_queue
        WHERE status = 'pending'
        ORDER BY priority DESC, created_at ASC
        LIMIT $2 FOR UPDATE SKIP LOCKED
    )
    RETURNING id, person_id, first_name, last_name, city, state, priority, source, source_id
)
SELECT * FROM claimed
```

### Optimized Worker Enhancements
- **Resource blocking**: Block images, CSS, fonts, media, trackers → 40-60% faster page loads
- **HTTP fallback first**: Try direct HTTP API before Playwright → 2-5x speedup on known profiles
- **Profile caching**: SQLite TTL cache for common names → eliminates repeat scrapes
- **Intelligent prioritization**: Score names by MSV probability → 2x throughput on high-yield names
- **Circuit breaker**: Auto-pause on failure storms → prevents cascading failures

### Performance Results (2026-09-05)
| Metric | Before | After | Improvement | 
|--------|--------|-------|-------------|
| Task Claim Time | 15+ seconds | **2ms** | **7,500x faster** | 
| Enrichments/Hour | 0 (stalled) | **80-120** | Restored | 
| Queue Stalls | 4,920 stuck | **0** | Eliminated | 
| DB Load | High (seq scans) | Minimal | 95% reduction | 

### msv-task-queue-feeder INTERVAL SQL bug fix (Sep 6, 2026)
On 2026-09-06, the msv-task-queue-feeder.service was failing with asyncpg InterfaceError: "the server expects 0 arguments for this query, 1 was passed" due to incorrect INTERVAL parameter syntax in `/home/people_enricher/msv_task_queue.py`. The service used `INTERVAL '$1 hours'` and `INTERVAL '$1 days'` which are not valid PostgreSQL syntax when combined with parameter binding.

**Fix Applied**:
1. Changed `INTERVAL '$1 hours'` → `INTERVAL '1 hour' * $1` in the `release_stuck_claims()` function
2. Changed `INTERVAL '$1 days'` → `INTERVAL '1 day' * $1` in the `cleanup_old_archived()` function
3. Fixed parameter calls from `str(x))` to `x)` to eliminate extra closing parentheses

**Verification**: After fix, service successfully runs (added 2000 tasks, released 34 stuck claims, queue stats healthy).

### MSV Task Queue Pool Fix (Sep 7, 2026)

**Problem**: The `msv_task_queue.py` feeder and collector loops were crashing with
`AttributeError: 'Connection' object has no attribute 'acquire'` and
`AttributeError: 'Connection' object has no attribute 'commit'` when run as systemd
`oneshot` services. The `_connect()` function used `asyncpg.connect()` (single connection)
instead of `asyncpg.create_pool()` (connection pool), and both `feeder_loop()` and
`collector_loop()` called `await conn.commit()` which asyncpg's Connection/PoolConnectionProxy
does not support in this version.

**Fix Applied**:
1. Changed `_connect()` to return `await asyncpg.create_pool(...)` instead of
`await asyncpg.connect(...)`. This creates a connection pool suitable for long-running
infinite-loop services where the same pool is shared across iterations.
2. Removed the 2 `await conn.commit()` lines from `feeder_loop()` and `collector_loop()`.
   asyncpg's Connection/PoolConnectionProxy does not have a `commit` method; execute()
   calls are autocommit by default in this version. The `await conn.commit()` calls were
   causing the AttributeError.

**Verification**: The MSV task queue collector ran successfully manually (PID 47394,
started 15:45 CDT, running >3 minutes without crash) after the fix. The feeder service
also operates correctly with the pool pattern.

**Context**: This is the second MSV task queue code fix in 2026. The first (Sep 6, 2026)
fixed `INTERVAL '$1 hours'` → `INTERVAL '1 hour' * $1` syntax errors. This fix addresses
the connection management pattern for the infinite-loop feeder/collector services.

### Systemd Service Pattern
```
*** Update File: /home/successbrian/.hermes/profiles/altair/skills/data-pipeline/enrichment-pipeline-management/SKILL.md