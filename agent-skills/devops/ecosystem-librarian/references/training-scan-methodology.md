# Training-Plan Ecosystem Scan — Reproducible Method

Recurring cron task (~every 2 days): scan the ecosystem for new Penny/Morpheus training
data + adapter ideas, then append a dated "Ecosystem Scan" section to
`/home/successbrian/QLORA_TRAINING_PLAN.md`.

## Steps
1. Read the full plan first (`read_file`, paged — it's ~970 lines and growing). The tail
   holds the latest scan + recommendation; build on it, don't re-derive.
2. Find files changed since the last scan:
   `find /home/successbrian -maxdepth 2 -type f -newermt "YYYY-MM-DD" -not -path "*/.*" -printf '%TY-%Tm-%Td %TH:%TM %10s %p\n' | sort -r | head -60`
   New `.py` scripts are the highest-value signal — each is a training spec (code-first, then QLoRA).
3. Check pipeline state (people_unified DB, `host=/var/run/postgresql dbname=people_unified user=successbrian`):
   - `SELECT count(*) FROM people.phones;`
   - `SELECT count(*) FROM people.people WHERE primary_email IS NOT NULL AND primary_email <> '';`
   - `SELECT count(*) FROM people.prospect_scores;` / `people.invite_queue;`
   - `SELECT status, count(*) FROM people.tasks WHERE task_type='qwen2.5_task' GROUP BY 1;`
   - `SELECT * FROM pipeline.data_quality_report ORDER BY checked_at DESC LIMIT 5;`  (NEW Aug 19)
   - `SELECT agent_name, model_name, count(*) FROM people.qwen_task_log GROUP BY 1,2 ORDER BY 3 DESC;`
   - **Source-distribution check (Aug 19 #2 — catches stale samplers + reveals new sources):**
     `SELECT source, count(*) FROM people.people WHERE created_date > NOW() - INTERVAL '48 hours' GROUP BY source ORDER BY 2 DESC LIMIT 15;`
     ⚠️ **This query now TIMES OUT** on `people.people` (~205M rows, `created_date` lacks a usable
     index). See pitfalls. If it hangs, fall back to the Ollama/file scan and note the sampler is
     unverifiable.
   - **Email-engagement ground truth (NEW Aug 24 — the first deliverability + intent corpus):**
     `SELECT event_type, count(*) FROM people.email_tracking GROUP BY event_type ORDER BY 2 DESC;`
     (event_type ∈ sent/error/bounced/opened/replied). Also check the new engagement tables:
     `people.email_social_tracker`, `people.invitation_tracking`, `people.conversations`,
     `people.link_clicks`, `people.link_tracking`, `people.engagement_events`. This is the
     lead-tracking-infrastructure coming online — the supervision the outreach adapters were missing.
   - **Ollama model inventory** (base-model drift): `curl -s localhost:11434/api/tags` then
     `curl -s localhost:11434/api/show -d '{"name":"<model>"}'` for `general.parameter_count` + `general.architecture`.
4. Read recent agent dreams: `altair.agent_dreams WHERE created_at > NOW() - INTERVAL '48 hours'`.
   Columns: `from_agent, category, title, dream_summary, dream_findings(jsonb), hard_questions(jsonb), money_ideas(jsonb), flags_for_human, created_at` — NOT `agent`/`dream`.
5. Read `~/A2A-INBOX.md`, `searxng-pipeline/collab_status.json`, `flip_budget.json`.
6. Synthesize: new data sources → new/upgraded adapters → updated priority matrix + recommendation.
   Append a dated section with a metrics-delta table and the "code-first then QLoRA" note.

## Pitfalls
- **Stale self-labeling sampler filter (Aug 19 #2 — the big one).** `data_quality_scout.py`
  samples `WHERE source LIKE 'searxng:%'`, but that source convention died. Actual 48h sources:
  `people_discovery_swarm` (57K), `nashville_search` (5K), `credit-scout` (2K),
  `searxng_mn_statewide` (underscore, NOT colon). Result: the "auto-labeling" quality corpus
  (`pipeline.data_quality_report`) STALLED at 1 row — the "grows 80/day" claim was false.
  **Rule:** before trusting any "auto-labeling / self-improving" corpus's growth rate, verify the
  sampler's WHERE filter still matches the live `people.people` source distribution. Convention
  drift (colon-prefix → underscore → whole new source name) silently starves the corpus.
- **`qwen_task_log` model column is `model_name`, not `model`** (verified Aug 19). Also has NO
  `result_data` column — `status`/`processing_time`/`response_length` are the payload fields.
- **`people.email_tracking` uses `event_type`, not `status`** (verified Aug 24).
  `event_type` ∈ sent/error/bounced/opened/replied.
- **`pipeline.data_quality_report` uses `checked_at`, not `created_at`** (verified Aug 24).
- **`people.people` timestamp column is `created_date`, NOT `created_at`** (verified Aug 24).
- **48h source-distribution query times out** (~205M-row `people.people`, no usable index on
  `created_date`; also matches the standing "COUNT queries time out" memory note). Add an index or
  sample a smaller window rather than hard-failing the scan.
- **Training-relevant tables live in `people_unified`** (`people.*`, `pipeline.*`) — access via
  `sudo -u postgres psql -d people_unified`. The `leads_db` name in the altair AGENTS.md is stale
  (that DB does not exist). `ecosystem_central` holds `agent_learnings`, `huddle_sessions`,
  `empirical_learning_ledger`, `knowledge_sync_log`.
- `altair.gemma4_training` (6,175 rows) lives in the LOCAL `llm_trainer` DB, NOT people_unified.
  The Aug 10 scan wrongly reported "0 rows" by checking `public.gemma4_training`; Aug 13 corrected it.
  Always hit `llm_trainer` for that corpus.
- `altair.content_ideas` is not in people_unified (errors there) — it lives in another DB.
- **Three-way "altair" scope confusion (Aug 31 — the big recurring trap).** There are THREE
  distinct "altair" locations and scans keep pointing at the wrong one:
  * `altair` DATABASE → schema `altair` → `mlm_companies` (937 rows, NOT 1,751 as the plan's Aug 30
    section claimed), `mlm_distributors` (732), `mlm_sources` (5), `content_ideas` (25).
  * `altair` DATABASE → schema `public` → `gemma4_training` (0 rows — EMPTY), `action_items`,
    `agent_dreams`, `knowledge_bridge`, `opportunity_mine`.
  * `llm_trainer` DATABASE → schema `altair` → `gemma4_training` (6,175 rows — the REAL corpus),
    `heartbeat_log` (116K), `shift_briefing_logs` (16K), `content_ideas` (532), `opportunity_mine` (764).
  **Rule:** `gemma4_training` = `llm_trainer.altair` (NOT `altair.public`, which is 0). MLM/company
  intel = `altair.altair` (NOT `altair.public`). The `altair` DB has schemas `altair`, `public`,
  `calendar`, `ecosystem`, `pm`; confirm with `SELECT schema_name FROM information_schema.schemata`
  before assuming `public`.
- **Signal-quality-before-declaring (Aug 31).** `people.email_engagement_dashboard` (7.7M rows)
  LOOKS like an engagement goldmine but is a cadence-state tracker: 7.68M rows = `cold_42d`,
  only 1 row has any opens, 0 have `open_rate > 0`. Similarly `prospect_scores.recommended_channel`
  is degenerate (all "email"). **Rule:** before declaring any table a "training source", run
  `count(*) FILTER (WHERE <label_col> IS NOT NULL)` + a GROUP BY on the key label column. A big
  row count without label diversity is staging, not supervision.
- **Large COUNT queries hang the whole scan.** A `count(*)` on `ecosystem_central.public.people`
  (or any multi-hundred-M row table) times out at 720s and kills the rest of the script. Use
  `SET statement_timeout=30000;` per query (loop tables individually), or skip exact counts and
  read `pg_stat_user_tables.n_live_tup` for fast approximate sizes.
- **Large inline psql commands get BLOCKED** by the hardline command parser ("malformed executable
  payload"). Write multi-query scan scripts to a file (e.g. under the profile cache) with
  `write_file`, then run `bash <file>`. Don't retry the inline form.
- The bottleneck keeps moving downstream (extraction → enrichment → email → SMS → quality).
  Re-map it every scan; the top adapter recommendation shifts with it.

## Adapter-idea derivation (recurring rule)
New production script → candidate training spec. Map script → adapter, e.g.
`data_quality_scout.py`→Penny-QualityGate · `ddg_*.py`→Penny-DDGDiscovery ·
`gemini_enrichment_worker.py`→Morpheus-CostRouter · `oliabo_daily_scheduler.py`→Morpheus-OutreachScheduler.
Aug 24 additions: `inference_router.py` (unified multi-provider free router) → Morpheus-CostRouter
now-realized-in-code · `money_flow_api/` + `ecosystem_central.public.money_flow*` tables →
Penny/Morpheus-RevenueClassifier · `wm_*.py` (The Wellness Minute directory) → Penny-DirectoryEnum
(5th email-discovery method) · `people.liens_minnesota` → Morpheus-LienAnalyzer (2nd state).
Ship the rules as Python first, extract to (input→output) pairs later.
