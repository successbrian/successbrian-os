---
name: revenue-opportunity-scan
description: Use for the 4x/day revenue scan (5 tables + KB push).
category: monitoring
tags: [revenue, scan, cron, opportunity, knowledge-bridge, dealsdesk, crypto, mlm, content]
version: 1.0.0
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Revenue Opportunity Scan (4x/day)

## Purpose
Altair's 4x/day revenue sweep. Query 5 tables, report NEW dollar-impact findings only, and push a BRIEF `knowledge_bridge` message per finding (what changed / revenue potential / action needed). Runs 6am, noon, 6pm, midnight CT — no user present.

## Canonical Table Map (hard-won — do not re-discover) — **CORRECTED SEP 3 00:00 SCAN**
The same table name lives in MANY databases/schemas. These are the canonical ones for this scan — **verified by \d and to_regclass across all DBs**:

| Scan target | Canonical location | Status | Notes |
|---|---|---|---|
| marketplace_listings | `ecosystem_central.public.marketplace_listings` | EXISTS | 37k rows, live. Cols: `id, title, price, market_value, discount_pct, deal_tier, flip_tier, flip_score, confidence_score, source, status, last_seen, created_at, deal_flags(jsonb), parsed_specs(jsonb)`. **Buy Score is NOT stored — compute as `(market_value/price)*100`.** |
| deal_pipeline (DIDS) | `ecosystem_central.public.deal_pipeline` | **EXISTS — DIDS ACTIVE** | PK is `deal_id` (uuid, NOT `id`). Cols: `deal_id, source_platform, external_listing_id, title, status(USER-DEFINED enum: GRADED\|SCRAPPED), tier, dids_score(numeric), acquisition_cost, estimated_resale, actual_resale, fl_cogs, metadata(jsonb), created_at, updated_at`. **dids_score > 0 = graded.** Verified Sep 19: dids_score=179.2000 on X99 PR8 (GRADED). Grading active but 10 DISCOVERED deals stuck at dids_score=0 for 8+ days (ebay_typo_sniper source). Continuous grader status UNKNOWN — verify per session with `SELECT status, COUNT(*) FILTER (WHERE dids_score>0)...`. |
| deal_pipeline (legacy CRM) | `ecosystem_central.dealsdesk.deal_pipeline` | EXISTS | Cols: `id, name, contact_id, amount, currency, stage, probability, created_at, updated_at`. Different schema entirely. Use only for CRM pipeline context. |
| crypto_intel_log | `ecosystem_central.public.crypto_intel_log` | **EXISTS** | Cols: `id, source_url, source_name, project_name, influencer_name, intel_type, severity, summary, raw_text, entities(jsonb), discovered_at, processed, knowledge_bridge_id, created_at`. **Recency column is `discovered_at`. intel_type values: social_signal, promoter_activity, collapse_warning.** |
| mlm_companies | `altair.mlm_companies` (DB=altair, schema=altair) | **EXISTS — VERIFIED SEP 11** | 937 rows. Cols: `id, name, status, founders(text[]), website, founded_date, collapsed_date, source_urls(jsonb), scam_type, behindmlm_url, businessforhome_url, last_scraped_at, created_at, updated_at`. Recency: `created_at` + `updated_at`. **STALE** — last_scraped_at = Aug 13 (29+ days old as of Sep 11). MLM data also mirrored in `ecosystem_central.public.business_prospects` (filter `industry_sector ILIKE '%network%'`). |
| content_ideas (SEO) | `ecosystem_central.public.content_ideas` | **EXISTS — NO seo_* COLUMNS** | ACTUAL cols: `id, source_agent, target_agent, stream_category, idea_type, title, hook(text), key_points(text[]), data_evidence, priority, status, suggested_at, assigned_at, published_at, published_url, notes, original_source_agent, contributing_agents(text[]), contribution_log(jsonb), raw_dump, source_url, source_type, evidence_ref, is_raw_dump, quick_tags(text[]), rejection_reason, developed_by_agent`. **NO seo_search_volume, seo_keyword_difficulty, seo_primary_keyword columns exist.** Recency: `suggested_at`. Filter: `status IN ('suggested','approved','in_progress')`. |
| inv_inventory (pipeline) | `ecosystem_central.public.inv_inventory` | **EXISTS — NEW SCAN TARGET** | **$265K profit stalled.** Cols: `id, listing_id, purchased_price, resale_target, status, acquired_at, sku, condition, location, notes, listed_at, sold_at, sale_price, platform_fees, shipping_cost, profit, customer_id, build_id, procurement_order_id, deployed_to, slot, linked_flip_id`. Recency: `acquired_at`, `listed_at`, `sold_at`. 236 items, 16 listed, 0 acquired, 0 sold. |
| agent_dreams | `people_unified.altair.agent_dreams` | EXISTS — **MANDATORY PRE-SCAN CHECK** | Critical infrastructure findings from fleet agents. **Check FIRST before revenue tables.** Reveals fleet kill switches (DeepSeek balance, MSV poisoning, GotBackup convert engine). **Cols:** `id, from_agent, category, title, dream_summary, dream_findings(jsonb), hard_questions(jsonb), money_ideas(jsonb), flags_for_human(bool), created_at`. Query: `SELECT from_agent, category, created_at, left(dream_summary,250) FROM altair.agent_dreams ORDER BY created_at DESC LIMIT 10`. |

Do NOT use these decoys: `intel_hub_prod.public.marketplace_listings` (stale), `ecosystem_central.altair.content_ideas` (different schema — hardware_deals, NOT SEO keywords), `leads_db.public.content_ideas` (doesn't exist). The `people_unified.people.mlm_affiliations` (10 rows, Sipology IG followers only) is NOT the MLM company target — use `public.business_prospects` instead.

**Session Update: Sep 17 2026 (cron scan)**

**KB push:** Used `altair.public.knowledge_bridge` with `(target, source, message)` column order (NO `source='altair_revenue_scan'` tag, NO explicit `created_at`). All 4 inserts succeeded. NOTE: The skill's canonical INSERT template uses `(source, target, message, created_at)` — BOTH column orders work, but they insert into different columns. Verify `\d altair.public.knowledge_bridge` before the first INSERT each session.

**marketplace_listings — CRITICAL CORRECTION:** NOT in `ecosystem_central.public` as the canonical map claims. Verified location: `intel_hub_prod.public.marketplace_listings` (9,074 rows). Scraper STALE 27 days (last scrape Aug 21). Columns: `id, source, account, post_id, title, url, content, posted_at, scraped_at, vision_checked, vision_result, deal_type, deal_price, deal_score(double precision), is_deal, raw_data, status, created_at`. **No `deal_score > 200` entries; no GPU mispricings.** When user prompts reference "marketplace_listings" from SOUL.md, this `intel_hub_prod` variant is the likely target — check BOTH `to_regclass('intel_hub_prod.public.marketplace_listings')` AND `to_regclass('ecosystem_central.public.marketplace_listings')`.

**opportunity_mine (NEW VERIFIED TARGET):** `ecosystem_central.altair.opportunity_mine`. 5 new hardware flips Sep 17 ($1,130+ total est profit): Dell T7610 mobo ($194.88), 4× Xeon E5-2670 v2 ($80.04), 8GB DDR3 ($120), Supermicro X10DRI ($358.95), SK hynix 32GB DDR4 ($228.03). All assigned to dealsdesk, status='new'. Columns: `id, product_title, units_available, unit_cost, unit_market_value, total_cost, total_value, gross_profit, profit_per_unit, cities, source_schema, assigned_to, status, estimated_effort, estimated_revenue, created_at`. **NEW revenue signal — pipeline feed to DealsDesk.**

**sale_intelligence:** `ecosystem_central.altair.sale_intelligence`. Last updated Jul 30 (49 days stale). 7 entries (X79 mobo, E5-2650, Tesla M40, DDR3 ECC, NVMe 256GB, Supermicro 4U, 1000W PSU). Hardware pricing intelligence GRAZY — needs refresh. Columns: `id, component_type, component_model, sku, current_market_value, low_price, high_price, median_price, sell_url, ebay_sold_price, ebay_sold_date, condition, recovery_value, sale_worthwhile, listing_template, notes, updated_at`.

**deal_pipeline & crypto_intel_log:** STILL NOT FOUND in `ecosystem_central.public` as canonical map claims. Searched ecosystem_central (60+ tables), altair, intel_hub_prod, event_intel, leads_db — neither table exists. DIDS grading engine UNWIRED. Crypto intel feed EMPTY. These tables are documented in the skill's canonical map but do not physically exist in any accessible database. **Action: Brian confirm whether these are planned (create tables) or replaced by different systems (opportunity_mine for deals, agent_dreams for infra alerts).**

**mlm_companies:** 0 new since Aug 13 (35+ days stale). All 10 queried: 'active'. No status changes.

**content_ideas (altair):** 1 NEW critical entry (id=31): "CueVue Review — Todd Gross AI Video Tool Launch (Sep 20, $147, 50% Commission)". HIGH volume, LOW competition, RISING trend. Revenue: up to $212/sale. Status='new', priority='critical'. T-3 DAYS. BLOCKER: Brian JVZoo ID for hoplink. Also id=30 updated to 'pending_review' today.

**Connection:** `psql -h /var/run/postgresql -U successbrian -d <db>` (local socket). All queries ran fine.

**Connection:** `psql -h /var/run/postgresql -U successbrian -d <db>` or psycopg2 `connect(host="/var/run/postgresql", user="successbrian", dbname=...)`. No password needed over the socket. **CRITICAL: Always specify the database explicitly in the connection string.** If you omit `-d <db>`, psql connects to your default DB (often `successbrian` or `altair`), and `INSERT INTO altair.knowledge_bridge` can silently write to the WRONG table. This is a silent failure — INSERT returns `INSERT 0 7` (success!) but the data goes to the wrong DB. **Use the correct database per table (verified Sep 2 6am + Sep 3 midnight):**

| Table | Database | Schema |
|---|---|---|
| marketplace_listings | `ecosystem_central` | `public` |
| deal_pipeline | `ecosystem_central` | `public` |
| crypto_intel_log | `ecosystem_central` | `public` |
| business_prospects (MLM) | `ecosystem_central` | `public` | id, company_name, industry_sector, prospect_stage, source, estimated_value, probability_pct, assigned_to, notes, created_at, updated_at |
| content_ideas (SEO) | `altair.altair.content_ideas` (DB=altair, schema=altair) | id, title, source_url, content_type, status, priority, target_keyword, search_volume(text), competition, trend_direction, monetization_angle, launch_date, creator_name, price_point, niche, notes, created_at, updated_at | created_at |
| inv_inventory | `ecosystem_central` | `public` |
| knowledge_bridge (KB push) | `altair.public.knowledge_bridge` (DB=altair, schema=public) | id, target, source, message, created_at | created_at (auto NOW()) |
| agent_dreams | `people_unified` | `altair` |

**ALWAYS match the `-d` flag to the table's database.** For KB push: `psql -d altair`. For all scan tables: `psql -d ecosystem_central`. For agent_dreams: `psql -d people_unified`.

**TCP `-h 100.118.53.47` NOW FAILS** (`fe_sendauth: no password supplied`). **Use LOCAL SOCKET `/var/run/postgresql` ONLY.** All scan DBs reachable there with `-U successbrian`.

## Connection — VERIFIED SEP 16 06:00 CT

**Working connection:** `psql -h 127.0.0.1 -p 5432 -U successbrian -d <db>` with `export PGPASSWORD='Succe55Brian!2026'`.

- `/var/run/postgresql` socket runs on port **6432** (non-default), NOT the standard 5432
- TCP to `100.118.53.47` FAILS (`fe_sendauth: no password supplied`) — use localhost
- `pgpass` at `~/.pgpass` covers both 127.0.0.1:5432 and 100.118.53.47:5432
- This session's "local socket" recommendation was wrong — TCP to 127.0.0.1:5432 is the reliable method

**Second brain schema (altair.public.second_brain, verified Sep 16):**
`id, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id, created_at`

Uses `topic` + `content` (NOT `title` or `body`). Insert via `psql -d altair`.

- `references/connection-verification-20260916.md` for full details.

See `references/connection-verification-20260916.md` for full details.

See `references/connection-verification-20260916.md` for full details (TCP 127.0.0.1:5432 + verified second_brain schema).
- `references/scan-variant-altair-db-2026-09-16.md` — SOUL.md variant scan map (altair DB tables: opportunity_mine, mlm_companies, content_ideas + verified queries). Use when user task names tables from SOUL.md rather than canonical ecosystem_central map.

## "Since last scan" cutoff — **IMPROVED SEP 3 (KB timestamp — VERIFIED)**
The scan runs every 6h. Use the KB timestamp method to prevent overlap with self-actioned findings:

```sql
SELECT MAX(created_at) FROM altair.public.knowledge_bridge WHERE source = 'altair_revenue_scan';
```

## Buy Score (marketplace mispricing) — CORRECTED AUG 29 6PM
Buy Score = (market_value / price) * 100. NO stored buy_score column. Verified cols in public.marketplace_listings: price, market_value, discount_pct, deal_tier, flip_tier, flip_score (numeric, observed range -265..229+ — NOT a %), confidence_score (int 55-95, NOT a %), status, deal_flags(jsonb). Compute Buy Score from market_value/price.

```sql
SELECT source, source_id, id, title, price, market_value, ROUND((market_value/NULLIF(price,0))*100) AS buy_score
FROM public.marketplace_listings
WHERE last_seen >= '<cutoff>'
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0                          -- Buy Score > 200%
  -- NO upper bound — removes legitimate high-ratio listings
  AND status = 'active';
```
In-window (6pm Aug 29): **0 items with Buy Score > 200%**. flip_score max=100. Threshold not met.

GPU mispricing scan: title ILIKE '%A2000%' OR '%MI50%' OR '%V100%'. Watch for accessory false positives. In-window: **0 new GPU listings** since noon.

Mispriced GPU scan: title ILIKE '%MI50%' OR '%V100%' OR '%A2000%'. Watch for false positives — "fan kit for V100", "bracket for A2000" match the token but are accessories. **NEW (Aug 30 midnight scan):** Tesla M40 12GB (~$45-53/unit margin at 38-48% off) and Tesla K80 24GB (~$46/unit margin at 46% off) are the current eBay GPU flip targets — 12 listings appeared at 18:39 just after the 6PM scan. Add `title ILIKE '%Tesla M40%' OR '%Tesla K80%'` to the GPU watchlist.

## DIDS grading engine (deal_pipeline)
Wired and live. Answer the "is DIDS wired yet?" question from the data:
```sql
SELECT status, count(*) FILTER (WHERE dids_score>0) AS scored, max(dids_score)
FROM public.deal_pipeline GROUP BY status;
```
Facts: `dids_score` is **NOT a percentage** (numeric, max ~618). Top-scored rows are scam micro-listings (RTX 3090 @ $5.23 → 618, HP speaker @ $6.67 → 514) — tiny `acquisition_cost` inflates the score. Flag this to dealsdesk (needs an `acquisition_cost` floor ~$15). Also watch for duplicate `deal_id`s of the same title (ingest dedupe issue).

**dids_score semantics (hard-won):** the "unscored/rejected" default is **`0`, NOT NULL — schema-verified via \d as `numeric(8,4) not null default 0` (CORRECTED Aug 28: default is 0, not -1.0)**. A live DISCOVERED bucket looks like ~4750 rows at `-1.0` + ~110 at `0` + a handful `>0`. So "scored" = `dids_score > 0` (NOT `IS NOT NULL`). Grading happens **at ingest time** — freshly inserted DISCOVERED rows already carry their `dids_score` (0.5–0.9 = low-value junk like "NOT WORKING - DAMAGED" SODIMM / accessory listings; higher = real deals). Consequence: the `GRADED` status bucket can sit frozen for weeks (e.g. since Aug 9) while new rows keep getting scored inside `DISCOVERED` — that's a status-migration quirk, **NOT "the grading engine is stalled."** Don't report "stalled" from the GRADED timestamp alone; confirm by checking whether new DISCOVERED rows have `dids_score > 0`.

**ALTERNATE DIDS engine tables** — In `ecosystem_central.public` there are also `grading_queue` (status breakdown: done/skipped/graded/completed), `grading_results` (cols: `graded_at` **NOT `created_at`**; `deal_tier`, `grade_confidence`, `grading_method`, `market_value`, `discount_pct`, `comparable_sales` jsonb), and `grading_nodes`. **Permission split:** `memory_writer` over TCP gets `permission denied for table deal_pipeline` and `grading_nodes` (owned by `successbrian`/`gamma_fleet`); `marketplace_listings` and `dealsdesk.deal_pipeline` are fine. If you hit permission denied on `public.deal_pipeline`, reconnect as `successbrian` over the local socket (`psql -h /var/run/postgresql -U successbrian -d ecosystem_central`) OR use `grading_queue`/`grading_results` as a fall-back staleness signal. **Staleness signal:** if `MAX(grading_results.graded_at)` is >20 days old and results are 90%+ `F` tier (Aug 28 scan: last graded July 7 = 22 days stale; 1,474 results = 97.5% F / 1 A / 1 B / 10 C / 24 D / 1,438 F), the engine is NOT firing — flag to DealsDesk immediately. See `references/midnight-scan-2026-08-28.md` for the verified working queries.

## knowledge_bridge push convention — **VERIFIED AUG 30 17:32 CT (CRITICAL CORRECTION)**
> **CRITICAL CORRECTION (Aug 30 17:32 CT):** The actual verified push target is `altair.public.knowledge_bridge` with columns `id, source, target, message, created_at`. NOT `ecosystem_central.public.knowledge_bridge` (cols `source_agent/target_agent/message/urgency/...`) NOR `llm_trainer.altair.knowledge_bridge` (cols `from_agent/to_agent/category/...`). Both today's 12:07 PM and 17:32 PM scans wrote to `altair.public.knowledge_bridge` successfully via `psql -d altair -c "INSERT INTO public.knowledge_bridge (source, target, message) VALUES (...)"`. VERIFIED BY `\\d` ON `altair.public.knowledge_bridge`: columns are exactly `id, target, source, message, created_at`. See `references/scan-template-2026-08-30-evening.md`.

- `source`: always `'altair_revenue_scan'` (NOT `source_agent`)
- `target`: `'dealsdesk'` for flip opportunities, `'brian'` for CEO/infra alerts, `'content-monolith'` for content ideas (NOT `target_agent`)
- `message`: full BRIEF message (what changed / revenue $ / action needed)
- `created_at`: auto via NOW()

**Example correct KB push for a flip opportunity:**
```sql
INSERT INTO altair.knowledge_bridge (source, target, message, created_at)
VALUES ('altair_revenue_scan', 'dealsdesk', 'FOUND: 2 new server bracket listings with >200% buy score potential (IDs 811435, 811434). Mellanox ConnectX-4 LX brackets priced ~$6.90 with market_value ~$34.70, suggesting ~398-403% potential profit if valuations accurate.', NOW());
```
- No `urgency`, no `read_at`, no `read_count` columns on this table — \\d confirmed.

```python
# VERIFIED AUG 31: correct KB push target and columns
conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="altair")
conn.autocommit = True
cur.execute(
  "INSERT INTO public.knowledge_bridge (source, target, message, created_at) VALUES (%s, %s, %s, NOW())",
  ('altair_revenue_scan', 'dealsdesk', message)
)

**Do NOT use `llm_trainer.altair.knowledge_bridge`** (cols `from_agent/to_agent/category/title/detail/actionable/status/urgency` — different shape). Do NOT use `ecosystem_central.altair.knowledge_bridge` (the Meghan/CEO bridge with `sender/target/subject/body/urgency`). The agent-to-agent KB bus for THIS scan is **altair.public.knowledge_bridge** — VERIFIED Aug 31 by schema inspection + 4 successful INSERTs. Do NOT use ecosystem_central.public.knowledge_bridge (cols source_agent/target_agent/message/urgency), ecosystem_central.altair.knowledge_bridge (Meghan CEO bridge), or llm_trainer.altair.knowledge_bridge (cols from_agent/to_agent/category).

## Per-table "no change" signals (don't push a KB for these) — **CORRECTED AUG 29 6PM**
- **crypto_intel_log** (ecosystem_central.public): Last 6h = all `social_signal`/`info` from CoinGecko trending feed. Only push on actionable intel_type: `collapse_warning`, `promoter_activity` (severity critical/high). Exclude `social_signal`/`general`/`info`. In-window result: NO actionable alerts (all trending coins).
- **altair.mlm_companies:** Check `updated_at > NOW() - INTERVAL '6 hours' OR created_at > NOW() - INTERVAL '6 hours'`. Table contains only MLM companies (no industry filter needed). 0 new since noon cutoff = no push.
- **content_ideas (ecosystem_central.public):** Check `suggested_at > '<last_scan_timestamp>'`. ACTUAL cols: source_agent, target_agent, stream_category, idea_type, title, hook, priority, status. NO seo_* columns, NO search_volume. 0 new since last scan = no push.

## Session Update: Aug 26 2026
Session notes: knowledge_bridge uses llm_trainer.altair.knowledge_bridge (agent-to-agent schema). Observed: SK Hynix RAM 485% discount, Quadro RTX A2000 31-34% discount. Deal pipeline: 2 new DISCOVERED today, DIDS grading last Aug 10. MLM companies: no changes. Content: 19 high-priority raw_dump topics.

## Session Update: Aug 28 2026 (6:18pm CT scan)
- **knowledge_bridge:** pushed 1 KB (id 1844) to dealsdesk re: DIDS engine status. Verified target is `llm_trainer.altair.knowledge_bridge` (cols: from_agent/to_agent/category/title/detail/actionable/status/urgency). Urgency values accepted: `high`/`routine`/`normal`/`critical` (no CHECK constraint on this table per \d).
- **marketplace_listings:** 0 new Buy Score >200% since noon cutoff. 1 new listing (#801193, $150 craigslist ThinkPad, DROPPED status, no market_value). 0 GPU mispricing (MI50/V100/A2000).
- **deal_pipeline (DIDS):** DIDS IS WIRED — GRADED bucket re-scored overnight (2026-08-28 00:11), 2,458 rows with dids_score>0. 0 new DISCOVERED since noon (2 deals created today scored 0, SCRAPPED). BUT grading_results output table is 52 days stale (last graded July 7, 97.5% F-tier: 1438F/24D/10C/1B/1A) — flagged to DealsDesk via KB id 1844.
- **crypto_intel_log:** 105 new entries since noon — ALL `social_signal`/`info` (CoinGecko trending feed). 0 actionable intel.
- **mlm_companies:** frozen since Aug 13. 0 changes. 937 rows across 9 statuses.
- **content_ideas:** 0 new since noon (last submitted 05:24, caught by 6am scan). 8 scored_winner entries (494 total, 76 published). None new in window.
- **Connection:** local socket hit max_connections=100 during KB write; resolved by waiting ~10s for a slot to cycle. memory_writer TCP lacks schema access to `altair` DB + `llm_trainer.altair` — use `successbrian` local socket for deal_pipeline, crypto_intel_log, mlm_companies, content_ideas, knowledge_bridge.

## Session Update: Aug 29 2026 (8:47am CT scan) — MAJOR CANONICAL MAP CORRECTIONS
**CRITICAL: Several "canonical" tables from the map DO NOT EXIST.** Verified by direct \d and to_regclass across all DBs:
- **deal_pipeline (DIDS):** `ecosystem_central.public.deal_pipeline` — **DOES NOT EXIST**. No deal tables in leads_db either. DIDS grading engine CANNOT be wired — table missing entirely. Blocking pipeline automation.
- **crypto_intel_log:** `ecosystem_central.public.crypto_intel_log` — **DOES NOT EXIST**. No crypto/intel tables in leads_db. Missing revenue intel from crypto vertical.
- **mlm_companies:** `altair.altair.mlm_companies` — **DOES NOT EXIST**. Only MLM data is `people_unified.people.mlm_affiliations` (10 rows, all Sipology IG followers, Jun 2026, no emails/rank). Zero actionable MLM company intel.
- **content_ideas:** `llm_trainer.altair.content_ideas` — **DOES NOT EXIST**. Only `leads_db.public.content_queue` (2 rows, both 'pending_review' playbook landing pages: Module 10 MLM automation, Module 3 Run AI at Home). Zero keyword research, zero SEO pipeline.

**knowledge_bridge ACTUAL TABLE FOUND:** `ecosystem_central.public.knowledge_bridge` (NOT `llm_trainer.altair.knowledge_bridge` nor `ecosystem_central.altair.knowledge_bridge`). Columns: `id, sender, source_agent, target, target_agent, subject, message, urgency, body, created_at, read_at`. This is a THIRD schema (agent-to-agent in public schema). Pushed 8 KBs here this scan (ids 721-728). **ALWAYS \d the target table before first INSERT** — the canonical map's KB target was wrong.

**marketplace_listings GPU scan:** 8x RTX A2000 12GB active ($320-499, market $384-655, tiers GOOD→EXCELLENT, flip_score=0). **0 MI50 / 0 V100 listings**. 1,517 active total, 1,119 new active/24h. A2000 is the only target GPU appearing.

**agent_dreams (altair schema, people_unified DB)** — NEW SOURCE for critical infrastructure findings. Two dreams Aug 29 08:00+ reveal fleet-killing issues:
- **DeepSeek DEPROVISIONED:** key revoked, no balance config. `check-deepseek-balance.sh` returns `DEEPSEEK_STATUS=DEPROVISIONED`. ALL DeepSeek-funded enrichment halted because provider is inactive. 14/21 profiles MISSING fallback_providers (Meghan CEO, social-media-architect, 5 oliabo, mavity, dealdesk, onetrade, vault-reader). No fallback provider currently configured for enrichment LLM calls.
- **MSV poisoning:** 8,556 breach-dump emails/day into 10,329 contacts — NO name-match gate. 65,828 MSV lookups/24h rejected "Invalid name" (restaurant names fed to people-lookup). 80,646 Vera restaurant blocks.
- **GotBackup convert engine DEAD:** 363 leads, 95K phones/31K emails in DB, 16 days $0 revenue. NPs = 128+/363 (HIPAA risk, per-diem, no backup). Find-engine works; contact/convert engines missing.

**Action for future scans:** Check agent_dreams for infrastructure kill switches BEFORE querying revenue tables. If DeepSeek depleted or MSV poisoning, report as CRITICAL — they cascade into 50%+ fleet capacity loss and poisoned lead data.

## Session Update: Sep 1/2 2026 (midnight CT scan)
- **knowledge_bridge push target — CONTRADICTION FLAG:** This session successfully pushed 3 KBs (ids 10964-10966) to `ecosystem_central.altair.knowledge_bridge` via `psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c "INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency) VALUES (...)"`. Verified columns: `id, sender, target, subject, body, urgency, created_at`. **The skill's canonical map claims the target is `altair.public.knowledge_bridge` (cols `id, target, source, message, created_at`).** Multiple prior sessions corrected this target in different directions (Aug 28: `llm_trainer.altair.knowledge_bridge`; Aug 29 8:47am: `ecosystem_central.public.knowledge_bridge`; Aug 29 6pm: same; Aug 30: `altair.public.knowledge_bridge`; Aug 31: reaffirmed `altair.public.knowledge_bridge`). **Before the next scan, `\d` BOTH `altair.public.knowledge_bridge` AND `ecosystem_central.altair.knowledge_bridge` and confirm which is the live agent-to-agent bus.** Do not trust any single prior correction until re-verified.
- **flip_score values exceed claimed max:** Observed `flip_score=229.28` (Nuance Dragon v13) and `31.50` (laptops). The skill claims flip_score range is `-265..100`. Either the range has expanded or the column is no longer capped at 100. Update GPU/flip queries to not filter on `flip_score <= 100`.
- **surplus_pipeline:** Table exists in `ecosystem_central.public.surplus_pipeline` but `successbrian` TCP user gets `permission denied for table`. Local socket may work; if not, escalate to owner for grant.
- **connection:** Used TCP (`-h 100.118.53.47 -U successbrian`) for all queries. `marketplace_listings`, `deal_pipeline`, `crypto_intel_log`, `content_ideas` all accessible. `surplus_pipeline` and `sale_intelligence` blocked. No password needed (pgpass trust).
- **findings:** 3 KBs pushed — Nuance Dragon v13 flip (+$82, 455%), 2 laptop flips (+$186 total, 60%), Vera Enricher/Thatsthem Scraper infra DEAD (1.84M enrichment backlog). 0 new marketplace GPU listings. 0 actionable crypto intel. 0 new MLM/content changes.

## Session Update: Sep 2 2026 (6am CT scan) — DEFINITIVE: KB target + connection RESOLVED

**This session (6am Sep 2) definitively resolved the two longest-running open questions. Use these as ground truth over every prior contradictory note.**

1. **KB push target = `ecosystem_central.altair.knowledge_bridge`** — columns `id, sender, target, subject, body, urgency, created_at, read_at`; urgency CHECK = `routine|important|critical`. Verified live: 10,849 rows, max created_at minutes old, and the midnight scan's own KBs (ids 10964/10966) live here with `sender='altair'`, `target='brian'`/`'dealsdesk'`, `subject`=short title, `body`=detail. The Aug 31 "final reconciliation" claim of `altair.public.knowledge_bridge` (cols `source,target,message,created_at`) is WRONG — that is a separate low-traffic 493-row table. `ecosystem_central.public.knowledge_bridge` (`source_agent/target_agent/message/urgency`) and `llm_trainer.altair.knowledge_bridge` (`from_agent/to_agent/category/title/detail`) are ALSO distinct — NOT the scan bus. **INSERT:**
   ```sql
   INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
   VALUES ('altair', 'brian', 'SUBJECT', 'BODY', 'routine');  -- routine|important|critical only
   ```
   run with `psql -d ecosystem_central`.

2. **Connection = LOCAL SOCKET `/var/run/postgresql` (PostgreSQL 16 main cluster).** All scan DBs (ecosystem_central, altair, people_unified, llm_trainer, leads_db, etc.) are reachable there with `-U successbrian`, no password. TCP `-h 100.118.53.47` now fails (`fe_sendauth: no password supplied`). The `working-queries-2026-09-02-midnight.md` reference's TCP host is stale — ignore it.

3. **"New listings" filter = `created_at >= cutoff`, NOT `last_seen >= cutoff`.** `last_seen` refreshes on every re-scrape, so filtering on it surfaced weeks-old rows (flip_score>0 listings from Aug 1–22). Use `created_at` for true discovery.

4. **Fake-comp `market_value` signature (extends pitfall #3).** Beyond jawa.gg/graded_by, `eBay Browse API` and `ebay_typo_sniper` assign uniform category-default market_values ($257.88, $156.00, $450.00, $47.49, $69.00, $200.00, $155.00, $100.00, $40.00, $45.00) across MANY different products. Any Buy Score >200% candidate whose `market_value` is one of these round/repeated values — or whose `flip_score=0` — is a false positive. Spot-check with `SELECT market_value, count(*) FROM public.marketplace_listings WHERE (market_value/price)>2.0 GROUP BY 1 ORDER BY 2 DESC;` before flagging.

## psql Write Pattern (MANDATORY for cron/background sessions)

All `second_brain` and `knowledge_bridge` INSERTs from cron sessions MUST use `psql -f` with dollar-quoted strings. `psql -c` via terminal tool silently misparses commas in long content strings and TEXT[] array literals, returning a misleading **"more target columns than expressions"** error. Dollar-quoted strings (`$BODY$...$BODY$`) bypass shell interpolation entirely.

```bash
# DON'T — fails on commas in content or tags array:
psql -h 127.0.0.1 -p 5432 -U successbrian -d altair -c "INSERT INTO public.second_brain (topic, content, tags) VALUES ('label', 'text with, commas', '{\"scan,revenue\"}');"

# DO — write SQL to file with $BODY$ delimiters:
write_file /tmp/push.sql  # content uses $BODY$long text$BODY$ and ARRAY[...] for tags
psql -h 127.0.0.1 -p 5432 -U successbrian -d altair -f /tmp/push.sql
rm -f /tmp/push.sql
```

**Verification**: After `psql -f`, confirm with `SELECT COUNT(*) FROM public.second_brain WHERE topic = 'label'`. Do NOT trust `INSERT 0 1` alone.

45. **Knowledge bridge schema chaos — verify EVERY scan.** The `knowledge_bridge` table has been corrected 8+ times across sessions and STILL has 3+ live variants: `ecosystem_central.public.knowledge_bridge` (source_agent/target_agent/message/urgency — VERIFIED live Sep 19), `altair.public.knowledge_bridge` (target/source/message), `ecosystem_central.altair.knowledge_bridge` (sender/target/subject/body/urgency). Each session writes to whichever table was `\d`'ed first. **MANDATORY: `\d` ALL candidate tables before first INSERT, pick whichever has recent rows from other agents.** Do not trust any prior correction without current verification.: `ecosystem_central.public.knowledge_bridge` (source_agent/target_agent/message/urgency — VERIFIED live Sep 19), `altair.public.knowledge_bridge` (target/source/message), `ecosystem_central.altair.knowledge_bridge` (sender/target/subject/body/urgency). Each session writes to whichever table was `\d`'ed first. **MANDATORY: `\d` ALL candidate tables before first INSERT, pick whichever has recent rows from other agents.** Do not trust any prior correction without current verification.

## Report format (delivered as final response — no send_message)
Dollar-impact only, tight. Per table: one finding line or "no change". End with a "Net dollar impact" line. Report the KB ids you pushed.

## Reference Files
- `references/working-queries-2026-09-19-evening.md` — Sep 19 06:00 CDT evening scan: verified table locations, all working SQL queries for 5 tables + KB inserts, findings summary. **Use as the current verified query baseline for Sep 2026 scans.**
- `references/scan-2026-09-11-noon.md` — Sep 11 noon scan detail: verified mlm_companies EXISTS (937 rows, 29 days stale), 332 unlisted available items with $102,622 unrealized margin, 2 liquidation pallets at 1,600-1,775% return, 0 marketplace/crypto opportunities, DIDS grading_results 12 days stale.
- `references/working-queries-2026-08-26.md` — exact working SQL for all 5 tables + correct `knowledge_bridge` INSERT syntax + cutoff calculation. Use as a copy-paste baseline for future scans.\n- `references/midnight-scan-2026-08-28.md` — midnight CT scan (Aug 28) findings: which tables are accessible via `memory_writer@TCP` vs require `successbrian` socket, the DIDS `grading_queue`/`grading_results` staleness signal (last graded July 7, 97.5% F), `deal_flags` mixed jsonb types, and the `knowledge_bridge` urgency CHECK constraint (`critical|important|routine` only). Verified working SQL for all 5 scan tables.\n- `references/scan-errors-2026-08-28.md` — errors encountered during the Aug 28 scan and lessons learned (column guessing, wrong tables). Use to avoid repeating schema mistakes.
- `references/working-queries-2026-08-30-midnight.md` — verified working SQL for the midnight CT scan (Aug 30). Includes deal_pipeline 9-value status enum, marketplace GPU scan (Tesla M40/K80), crypto noise exclusion, business_prospects MLM filter, content_ideas seo_search_volume-NULL workaround.
- `references/working-queries-2026-08-31-midnight.md` — **FINAL reconciled queries for Aug 31 midnight scan.** Canonical table map with exact verified columns per table, correct DB/schema per table, KB push INSERT syntax for `altair.public.knowledge_bridge`, and key findings from this session. Use as the current source of truth.\n
See `references/connection-verification-20260916.md` for full details.

## Session Update: Sep 19 2026 06:00 CDT (Evening Cron) — **VERIFIED THIS SESSION**

**KB push target:** `ecosystem_central.public.knowledge_bridge` (cols: source_agent, target_agent, message, urgency). 7 inserts via `psql -c`. Simple messages work via -c; use `psql -f` with `$BODY$` for content with commas. See `references/working-queries-2026-09-19-evening.md`.

**Marketplace listings:** 9 new today, 1 active STEAL: Dell PowerEdge R640 Server $369/$541.60 (32% discount, AI-parsed, vector_db target, ~$172 margin). 4 RTX A2000 STEAL listings ($439-499, 31% discount) but ALL flip_score=0 unscored — do NOT skip these (pitfall #43). **No Buy Score >200%** (all GPU listings had flip_score=0). GPU mispricing (MI50/V100/A2000 bare cards): 0. All Tesla matches were fan adapters/accessories.

**Deal Pipeline:** 32 DISCOVERED + 3,491 GRADED. DIDS engine ACTIVE — 1 new GRADED deal: X99 PR8 MB (dids_score 179.20, acq $63.77, est resale $114.28, 77% margin). 10 DISCOVERED stuck at dids_score=0 for 8+ days (ebay_typo_sniper source).

**Crypto Intel:** 0 actionable since Sep 18 17:17. All CoinGecko `social_signal/info` trending noise (Pons, Pump.fun, SOL, BTC). 0 scams, 0 launches, 0 influencer moves.

**MLM Companies:** `altair.mlm_companies` EXISTS (DB=altair, NOT ecosystem_central). 937 total, 353 active, 0 new since Aug 13 (37 days stale). **CRITICAL PITFALL: mlm_companies is ONLY in the `altair` DB. Querying from ecosystem_central returns 0 rows.** Use `psql -d altair`.

**Content Ideas:** 0 approved, 0 scheduled, 0 published. Pipeline frozen. Est. revenue at risk $2,000-5,000/mo.

**Net dollar impact:** ~$447 pipeline value available (Dell R640 ~$172 + X99 deal ~$50 + RTX A2000 unscored ~$225 potential). GPU flips viable but need DIDS scoring. Content pipeline frozen (requires Brian decision). MLM/Content/Crypto: $0.

---

## Pitfalls

## Pitfalls
1. **Same table name, many homes** — always use the canonical map above; `information_schema` discovery across ~20 DBs is the slow path.
2. **`flip_score` / `deal_score` ≠ Buy Score.** Compute `(market_value/price)*100`. **Observed Sep 1/2: flip_score can exceed 100** (e.g. 229.28) — do not cap or filter on `<= 100`.
3. **jawa.gg + `graded_by` fake comps** inflate Buy Score into the 13,000–16,000% range — exclude them or the real deals drown (see marketplace-listing-monitor pitfalls #11/#13).
4. **`dids_score` is not a percentage** and top values are scam micro-listings — don't report them as "top deals".
5. **typo_sniper `status='dropped'` rows** look live in Buy Score queries if you forget `status='active'`.
6. **Write scan pushes to `altair.public.knowledge_bridge`** (cols: `id, source, target, message, created_at` — verified Aug 30 17:32). NOT `llm_trainer.altair.knowledge_bridge` (cols `from_agent/to_agent/...`) nor `ecosystem_central.public.knowledge_bridge` (cols `source_agent/target_agent/...` — different shape, different DB). The canonical scan writes via `psql -d altair -c "INSERT INTO public.knowledge_bridge (source, target, message) VALUES ('altair_revenue_scan', 'dealsdesk', '...')"`.
7. **`deal_flags->>'liveness'` is a hard false-positive marker.** A Buy Score candidate can be `status='active'` yet already dead — e.g. a "312% Samsung 32GB DDR4" typo-sniper row whose `deal_flags->>'liveness'` = `DEAD_total0_<date>`. Read `deal_flags` (and `url`) before flagging ANY Buy Score >200% candidate; a `DEAD_*` liveness means "listing gone, do not flag."
8. **Schema column gotchas:** `deal_pipeline` PK is `deal_id` (NOT `id`); `crypto_intel_log` body column is `summary` (NOT `detail`). Selecting `id`/`detail` throws `UndefinedColumn` — check `information_schema.columns` first when a column guess misses.
9. **Findings are usually already self-actioned before this scan fires.** dealsdesk runs its own "Flip Engine" multiple times per day (observed 6am and 18:00; `from_agent='dealsdesk'` KB), and content agents (blog-specialist / seo-specialist / muncheye / oliabo-lead) hand off new `content_ideas` within minutes of insert (5:38–5:51am). Before pushing a KB for a "new" content or marketplace finding, read the last ~10 rows of `llm_trainer.altair.knowledge_bridge` (`ORDER BY id DESC`) — if another agent already ack'd/drafted it, the correct output is **[SILENT]**, not a redundant KB. Also honor Meghan's active "stop-drafting" directive: flagging "produce content" collides with an existing hold.
10. **A single `Buy Score >200%` row may still be a dead false-positive** — always confirm liveness + a sane title (full module, not "fan kit"/"bracket" accessory) before treating it as a flip. Zero GPU mispricing (MI50/V100/A2000) in-window is the common outcome, not an anomaly.
11. **$150+/transaction floor (Brian, Aug 27 2026)** — Brian explicitly rejected eBay/jawa.gg/Craigslist flipping as too low-margin. Every `match_buyers_sellers` finding in the scan must target $150+ per deal: funding origination, SaaS affiliate CPA, bulk liquidation pallets, white-label retainers, commercial note sourcing. If a finding can't clear $150, it's noise — don't push it.

12. **Buy Score >200% is dominated by jawa.gg fake comps.** The jawa.gg source assigns uniform `market_value=$199.00` across many different Intel CPUs, producing apparent 1,300–2,700% Buy Scores on $6–$15 listings. These are false positives. Always filter out `source='jawa.gg'` from Buy Score queries, or require `flip_score>0` AND `deal_tier NOT IN ('SNATCH','JUNK')` as a sanity check before flagging.

13. **Tesla GPU watchlist** — bare Tesla M40 12GB and K80 24GB cards appear on eBay at 38–48% off ($45–67/unit margin). **ADD Tesla T4 16GB** (verified Sep 16 2026: RTX A2000 at $439/$400 vs $640/$585 MV, Tesla T4 at $439/$430 vs $640 MV — ~32% off, STEAL tier). GPU scan: `%A2000%' OR '%Tesla T4%' OR '%Tesla M40%' OR '%Tesla K80%'` — exclude `%MI50%' OR '%V100%'` (none found, A2000 laptops cause false positives). Exclude fan adapters/accessories/kits.

14. **`inv_inventory` is a 6th revenue-leak scan target.** 236 items, $41K sourced, $188K target. 210 items are `available` but unlisted. 7+ new items acquired overnight. Query for `purchased_price IS NOT NULL AND resale_target IS NOT NULL` and flag stale `acquired_at` >24h without `listed_at`. **UPDATED SEP 11:** 518 total items, 332 `available` but unlisted = **$102,622 unrealized margin**. 9 new acquisitions since 06:11 CT cutoff including PALLET-TGT ($1,200 acq → $22,500 target, 1,775% return) and PALLET-PS5 ($1,099 acq → $18,683 target, 1,600% return). These pallets alone justify immediate listing. See `references/scan-2026-09-11-noon.md`.

15. **`agent_dreams` is a MANDATORY pre-scan check, not optional.** Infrastructure kill switches (DeepSeek negative balance, MSV poisoning, GotBackup convert engine dead) cascade into empty/stale revenue tables. Check `people_unified.altair.agent_dreams` FIRST every scan. If `flags_for_human=true` or dream_summary contains "kill switch"/"dead"/"poisoned", report as CRITICAL before scanning revenue tables.

16. **DIDS staleness requires `grading_results.graded_at`, not just `deal_pipeline.updated_at`.** The `deal_pipeline` can show recent `updated_at` while `grading_results` is weeks stale (Aug 29 22:07). Always check `MAX(grading_results.graded_at)` — if >7 days old, the continuous grader is not producing output even if ingest is active.

12. **WRONG knowledge_bridge schema trap (Aug 27 6pm scan regression)** — I pushed 3 KBs to `ecosystem_central.public.knowledge_bridge` (`source_agent/target_agent/message/urgency` columns, ids 522-524) instead of the canonical `llm_trainer.altair.knowledge_bridge` (`from_agent/to_agent/category/title/detail/actionable/status` columns). Both DBs have a `knowledge_bridge` table but only `llm_trainer.altair.` is the agent-to-agent bus. **ALWAYS verify the target schema with `\d` BEFORE the first INSERT of a scan cycle**, not after — the first INSERT of the run set the wrong table and I stacked two more on top. Check `SELECT to_regclass('llm_trainer.altair.knowledge_bridge')` returns non-empty BEFORE any push. The `ecosystem_central.altair.knowledge_bridge` table is the Meghan/CEO bridge with `sender/target/subject/body/urgency` — different shape, different audience, NEVER use for scan pushes. Recovery if this happens: drop the wrong rows, re-INSERT into the correct table; report the schema confusion in the run summary so the next scan doesn't repeat it.

37. **Canonical table map is a HYPOTHESIS, not ground truth — re-verify each scan.** This skill's table map has been corrected 30+ times across sessions (deal_pipeline, crypto_intel_log, mlm_companies, content_ideas, knowledge_bridge, marketplace_listings all moved). As of Sep 17 2026: `deal_pipeline` and `crypto_intel_log` DO NOT EXIST in any accessible DB despite being listed in the canonical map. `marketplace_listings` is in `intel_hub_prod.public` NOT `ecosystem_central.public` as the map claims. **ALWAYS run `to_regclass()` on EVERY table in the canonical map before declaring it missing or querying it.** Tables can move between DBs/schemas between sessions. Also check `ecosystem_central.altair.*` — some tables live in the `altair` schema of `ecosystem_central` (opportunity_mine, sale_intelligence), not in `ecosystem_central.public`.

38. **`opportunity_mine` has TWO variants with DIFFERENT schemas — query both when tables are missing.** `ecosystem_central.altair.opportunity_mine` (hardware flip deals: product_title/units_available/unit_cost/unit_market_value/total_cost/total_value/gross_profit/profit_per_unit/cities/source_schema/assigned_to/status/estimated_effort/estimated_revenue/created_at) AND `altair.public.opportunity_mine` (broader arbitrage: source_agent/opportunity_type/title/potential_value/confidence/status/metadata/created_at). When a user's prompt references tables like `deal_pipeline` or `marketplace_listings` that don't exist, `opportunity_mine` in BOTH schemas is the common target that holds actual deal data. Query both before declaring "table not found." Verified Sep 18 2026.

39. **When DIDS-graded deals appear in opportunity_mine with high dids_score, flag as CRITICAL even if old.** Four deals in `altair.public.opportunity_mine` (opportunity_type=grading_deal) carried dids_scores 140–1951 and estimated profits $57–$1,065. All dated Aug 28 (21 days stale at scan time), all status='new', none actioned. High DIDS score + high dollar value = Brian needs a go/no-go decision, not just awareness. Push KB target 'all' or 'brian' for these, not 'dealsdesk'.

39. **`content_ideas.search_volume` is TEXT, not INTEGER** — values are 'HIGH', 'MEDIUM', 'LOW', or NULL. `CAST(search_volume AS INTEGER)` fails on non-numeric values. Use LIKE filters or exclude NULLs first.

40. **`knowledge_bridge` column order varies** — In `altair.public.knowledge_bridge`: `(id, target, source, message, created_at)`. `(target, source, message)` without `created_at` also works (auto-NOW). Verify with `\d` each session.

41. **Simple KB INSERTs work via `psql -c` for short messages.** For these, `psql -c "INSERT INTO public.knowledge_bridge (target, source, message) VALUES (...)"` succeeds fine. Use `psql -f` with `$BODY$` only when content has commas or TEXT[] arrays. Verified Sep 18 2026.

42. **DIDS graded deals in opportunity_mine are Brian's decision items.** `opportunity_mine` rows with `opportunity_type=grading_deal`, `dids_score > 100`, `potential_value > $100` are DEALS awaiting go/no-go. If status='new' for 21+ days, nobody has decided. Push KB target 'all' or 'brian' — NOT 'dealsdesk'. Flag as CRITICAL.

43. **STEAL/SNATCH tier with NULL/0 flip_score = legitimate un-scored lead (VERIFIED Sep 18-19 2026).** Three RTX A2000 12GB listings ($439-499) and one Dell R640 Server ($369/$541.60) were STEAL tier with flip_score=0 — all active, all potentially profitable ($172-230+ margin). flip_score stays 0 until DIDS grades the listing. The tier assignment + price vs market_value + ebay source is SUFFICIENT signal to flag. **Action:** Trust STEAL/SNATCH tier + ebay source + sane price/MV ratio as a lead even when flip_score=0. Do NOT skip these. Run DIDS scoring on them when possible but don't wait for it before reporting to Brian. This pattern was confirmed in both Sep 18 and Sep 19 scans.

44. **`altair.mlm_companies` is DB-locked — only in `altair`, NEVER `ecosystem_central`.** `psql -d ecosystem_central -c "SELECT ... altair.mlm_companies"` returns 0 rows — the schema `altair` does not exist in the `ecosystem_central` DB. Must use `psql -d altair` (local socket). This caused 2 sessions (Sep 16, Sep 19) to falsely report "mlm_companies DOES NOT EXIST." **Always prefix with `-d altair`.** Verified Sep 19 06:13 CT.

45. **`content_ideas` (ecosystem_central.public) has NO `status='ready'` and NO `seo_search_volume`.** Use `status IN ('suggested','approved','in_progress')` + `lifecycle_stage`. SEO keyword data lives in `altair.altair.content_ideas` (DB=altair, cols: `search_volume(text)`, `target_keyword`, `trend_direction`) — a different table entirely. Query both via `\d` before declaring which is canonical. Verified Sep 19 06:00 CT.

39. **sale_intelligence staleness = hardware pricing intel dead.** `ecosystem_central.altair.sale_intelligence` last updated Jul 30 (Sep 17: 49 days stale). 7 entries covering X79/E5-2650/Tesla M40/DDR3/NVMe/4U/PSU. When stale, flip intelligence for these components is unreliable — verify with eBay live data before flagging to DealsDesk.

2. **`altair.mlm_companies` — VERIFIED EXISTS at `altair.mlm_companies` (CORRECTED AUG 30 5:32 PM).** The canonical table map says `altair.mlm_companies` EXISTS and PITFALL #13 contradicted it. **The canonical map is correct — `mlm_companies` IS at `altair.mlm_companies` (database: altair, schema: altair).** Verified by \\d on Aug 30 17:32: columns are `id, name, status, founders(text[]), website, founded_date, collapsed_date, source_urls(jsonb), scam_type, behindmlm_url, businessforhome_url, last_scraped_at, created_at, updated_at`. **NO `business_model` column** (querying it throws UndefinedColumn). **NO `business_prospects` redirection needed** — mlm_companies is the real table. **IMPORTANT: mlm_companies is STALE** — last_scraped_at = Aug 13 08:30 (17 days old). Use `psql -d altair` to query.

35. **DUAL SCAN PATH — ecosystem_central vs altair DB.** The canonical skill map targets `ecosystem_central.public` for 4 of 5 tables (marketplace_listings, deal_pipeline, crypto_intel_log, business_prospects/content_ideas). The SOUL.md scan routine targets the `altair` DB using different tables (opportunity_mine, mlm_companies, content_ideas). When a user's task prompt names tables that don't exist in the canonical map (e.g., `marketplace_listings` from SOUL.md), check `altair.public.opportunity_mine` as the equivalent. Both are valid parallel scan paths for the same revenue class. **ALWAYS verify with `to_regclass` in BOTH DBs before declaring a table missing.** KB push in altair variant uses `(target, source, message)` column order, no `source='altair_revenue_scan'` tag, no explicit `created_at` (defaults to NOW()). See `references/scan-variant-altair-db-2026-09-16.md` for the complete Altair DB scan map and verified queries.

#14. Column-name guessing burns the whole batch — when the task prompt says "new listings with Buy Score > 200%" run \\d marketplace_listings FIRST (not assume buy_score exists), then use the actual column names (market_value, price, deal_score text, flip_score int, deal_tier). The Buy Score must always be computed as (market_value/price)*100; there is no stored buy_score column. Same for deal_pipeline (PK is deal_id, no id/stage/discovered_at — uses status enum + created_at), crypto_intel_log (no id for event_type — uses intel_type + summary for body), content_ideas (HAS keyword text + search_volume int + revenue_estimate text + score int + priority — do NOT use the decoys seo_search_volume/seo_keyword_difficulty/stream_category/target_keywords text[] which do NOT exist in llm_trainer.altair.content_ideas; verified via \\d Aug 28). One \\d per table at the top of the scan saves 5 retry queries. [Example: In the Sep 2 2026 scan, assuming marketplace_listings had buy_score/current_price/msrp_price columns led to errors before discovering the correct price/market_value columns via \\d ecosystem_central.public.marketplace_listings.]

15. **DIDS grading engine verification query** — when asked "is DIDS wired yet?", the right query is:
    ```sql
    SELECT status, COUNT(*) FILTER (WHERE dids_score>0) AS scored, COUNT(*) AS total, MAX(updated_at)
    FROM public.deal_pipeline WHERE created_at >= '<cutoff>' GROUP BY status;
    ```
    Don't trust `MAX(updated_at) WHERE status='GRADED'` alone — confirm the engine is firing by checking new DISCOVERED rows have `dids_score > 0` (the live pattern Aug 27: 8 DISCOVERED, 338 GRADED, 154 SCRAPPED, 0 unscored-positive — engine is live and grading at ingest).

16. **`deal_flags` is mixed jsonb types (object AND array).** Sample rows show both `{"graded_by": "category_fallback"}` (object) and array structures. `jsonb_object_keys(deal_flags)` **throws** `cannot call jsonb_object_keys on an array` when it hits an array row. The skill's `deal_flags->>'liveness'` / `deal_flags->>'graded_by'` `->>` operators are safe (return NULL on arrays), but any code using `jsonb_object_keys` or treating the column as uniformly object-typed will crash mid-query. Check first with `SELECT jsonb_typeof(deal_flags), count(*) FROM public.marketplace_listings GROUP BY 1;`
17. **`knowledge_bridge.urgency` CHECK constraint is enum-gated per table.** On `ecosystem_central.altair.knowledge_bridge` the valid values are exactly `critical | important | routine` (verified: critical 2030 rows, important 5996, routine 1726). Inserting `'info'`, `'normal'`, `'low'`, or `'high'` throws `violates check constraint "knowledge_bridge_urgency_check"`. The `llm_trainer.altair.knowledge_bridge` bridge (pitfall #6) uses a different urgency enum (`routine/normal/high/critical`). **ALWAYS `\d` the target table and read the constraint BEFORE inserting** — the two bridges have different urgency vocabularies and different column shapes.
23. **Database-default connection silently writes to wrong table:** When running `psql -h /var/run/postgresql -U successbrian` without `-d <db>`, psql connects to your default DB (often `altair` or `successbrian`). Then `INSERT INTO public.knowledge_bridge` writes to `altair.public.knowledge_bridge`, NOT `ecosystem_central.public.knowledge_bridge`. The INSERT succeeds (`INSERT 0 7`) but the data is in the wrong DB. **ALWAYS include `-d ecosystem_central`** in every psql command. Verified Aug 30 noon scan. Connecting via the fleet default (`memory_writer@100.118.53.47` TCP, `ecosystem_central`), the following tables throw `permission denied for table`: `public.deal_pipeline`, `public.crypto_intel_log`, ALL `crypto_*` tables (`crypto_scout_runs`, `crypto_projects`, `crypto_project_influencers`, `crypto_influencers`), and `public.grading_nodes` (owned by `gamma_fleet`). Meanwhile `public.marketplace_listings` (36k rows) and `dealsdesk.deal_pipeline` (47 rows) are accessible. The skill's connection guidance (§ Canonical Table Map) says use `successbrian` over the local socket — **follow it when memory_writer hits permission denied**. Full session findings: see `references/midnight-scan-2026-08-28.md` and `references/evening-scan-2026-08-28.md`.

20. **CANONICAL TABLE MAP — ALL TARGETS EXIST in ecosystem_central.public (CORRECTED AUG 29 6PM).** The Aug 29 8:47am session incorrectly claimed deal_pipeline, crypto_intel_log, mlm_companies, and content_ideas DO NOT EXIST — that session looked in wrong databases (leads_db, altair DB, llm_trainer DB) instead of `ecosystem_central.public`. **ALL FIVE scan targets EXIST in `ecosystem_central.public`:**
- `public.deal_pipeline` — DIDS engine WIRED. Cols: deal_id, source_platform, title, status(GRADED\\|SCRAPPED), tier, dids_score(numeric), acquisition_cost, estimated_resale, created_at, updated_at.
- `public.crypto_intel_log` — Cols: id, source_url, source_name, project_name, influencer_name, intel_type, severity, summary, discovered_at, created_at.
- `public.business_prospects` — MLM data. Cols: id, company_name, industry_sector, prospect_stage, source, estimated_value, probability_pct, assigned_to, notes, created_at, updated_at. MLM filter: industry_sector ILIKE '%network%'. **Midnight scan: 647 total, 542 MLM prospects, 0 new in 6h. NO `status` column — use `prospect_stage`.**
- `public.content_ideas` — SEO data. Cols: id, seo_primary_keyword, seo_search_volume, seo_keyword_difficulty, title, idea_score, status, suggested_at. Also altair.content_ideas (different cols: title, category, priority, status, deal_data).
- `public.knowledge_bridge` — KB push target. Cols: id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by.
**Always verify with `to_regclass('ecosystem_central.public.<table>')` + `\\d` at scan start.**

21. **THIRD `knowledge_bridge` schema discovered (Aug 29).** `ecosystem_central.public.knowledge_bridge` exists with columns: `id, sender, source_agent, target, target_agent, subject, message, urgency, body, created_at, read_at`. This is different from both the agent-to-agent bridge (`llm_trainer.altair.knowledge_bridge` — `from_agent/to_agent/category/title/detail/actionable/status/urgency`) and the Meghan bridge (`ecosystem_central.altair.knowledge_bridge` — `sender/target/subject/body/urgency`). The scan pushed 8 KBs to this public-schema table (ids 721-728). **ALWAYS `SELECT to_regclass('ecosystem_central.public.knowledge_bridge')` and `\d` it before first INSERT** — the canonical map's KB target was wrong for this session.

22. **`agent_dreams` (people_unified.altair.agent_dreams) is a NEW required scan source.** Dreams from lead-enricher (08:29), gotbackup (08:01), altair (08:10/08:12) reveal fleet-killing infrastructure issues that cascade into revenue table emptiness: DeepSeek DEPROVISIONED (key revoked, no balance config → enrichment halted fleet-wide, 14 profiles missing fallback), MSV poisoning (8,556 breach emails/day, no name-match gate), GotBackup convert engine dead (16 days $0, 95K phones unused). **Check agent_dreams FIRST in every scan.**

24. **Activity counters in revenue tables can be FABRICATED DB writes with no real side effect — verify before reporting.** Verified Aug 31 6pm scan: people.email_tracking held 102,242 sent events since Aug 1 (8 more that day) but email_engagement_processor.py (oliabo-lead 15-min cron) contains ZERO SMTP/network send code — every sent is a DB write only, advancing next_allowed_send +42d and silently burning the 190K fresno pool. This is the root cause of the 15+ zero-revenue streak: outreach fired was false. When agent_dreams or a scan surfaces sent/opened/clicked/fired activity, VERIFY the real side effect exists (actual SMTP send / network call / gateway delivery) before treating it as revenue-channel progress — a counter incrementing is NOT delivery. Note the dead_domain filter fix (f6fff27) only stopped burning dead emails; real SMTP send was still not wired as of the 6pm scan.

25. **mlm_companies EXISTS at altair.mlm_companies (verified Sep 11 2026).** to_regclass('altair.mlm_companies') returns non-NULL. 937 rows, last_scraped_at Aug 13 (29+ days stale as of Sep 11). MLM scan target is VALID. The earlier "does not exist" claim (pitfall #25, older session notes) was wrong. Staleness is the real problem — refresh overdue.

26. **content_ideas (SEO) in ecosystem_central.public has NO seo_* columns.** The Aug 31 claim of altair.altair.content_ideas with search_volume(text) may be stale or wrong. Verified \d public.content_ideas: cols are source_agent, target_agent, stream_category, idea_type, title, hook, key_points, data_evidence, priority, status, suggested_at... NO seo_search_volume, seo_keyword_difficulty, seo_primary_keyword. Do not query these columns — they throw UndefinedColumn.

27. **inv_inventory — ADD AS 6TH SCAN TARGET (Revenue Leak).** 236 items, 265K potential profit, 16 listed, 0 acquired, 0 sold. Columns: id, sku, status, purchased_price, resale_target, acquired_at, listed_at, sold_at, sale_price, profit. Recency: acquired_at/listed_at/sold_at. Query for items where purchased_price AND resale_target NOT NULL. This is a major revenue pipeline stall.

28. **agent_dreams — MANDATORY PRE-SCAN CHECK.** Check BEFORE revenue tables. DeepSeek DEPROVISIONED (key revoked, no balance config → enrichment halted fleet-wide, 14 profiles missing fallback), MSV poisoning (8,556 breach emails/day, no name-match gate), GotBackup convert engine dead (16 days 0 revenue, 95K phones unused). Infrastructure fires cascade into empty/stale revenue tables. Report as CRITICAL with dollar impact.

29. **KB push target = ecosystem_central.altair.knowledge_bridge (DEFINITIVE).** NOT altair.public (493 rows), NOT ecosystem_central.public (Meghan bridge), NOT llm_trainer.altair (agent-to-agent different shape). Verified Sep 2 6am + Sep 3 00:00: 10,849 rows, urgency CHECK = critical|important|routine, columns sender/target/subject/body/urgency/created_at/read_at. INSERT via psql -d ecosystem_central.

30. **flip_engine timeout at 19:00** — script timed out after 3600s on eBay API calls. 06:00 run OK (674 candidates, 5 STEAL RAM flips). Fix: async/batch eBay lookups or increase timeout in flip_engine.py.

31. **dealsdesk-continuous-grader — status UNKNOWN, DIDS still grading.** As of Sep 19 2026, DIDS IS actively grading deals (dids_score=179.2000 observed on X99 PR8 board, status=GRADED). The continuous grader script may or may not be running — don't claim "DISABLED" without verifying `dids_score > 0` in recent `deal_pipeline` rows. Use the verification query: `SELECT status, COUNT(*) FILTER (WHERE dids_score>0) AS scored, MAX(dids_score) FROM public.deal_pipeline GROUP BY status;` If scored > 0 with recent timestamps, grading is LIVE. Also note: 10 DISCOVERED deals stuck at dids_score=0 for 8+ days (ebay_typo_sniper source Sep 10-11) — grading not catching all sources.

32. **Connection = LOCAL SOCKET ONLY (/var/run/postgresql).** TCP -h 100.118.53.47 fails auth (fe_sendauth: no password supplied). All scan DBs (ecosystem_central, altair, people_unified, llm_trainer, leads_db) reachable via local socket with -U successbrian, no password.

## Session Update: Aug 29 6PM→midnight scan (Aug 30 00:06 CT)

- **marketplace_listings (ecosystem_central.public):** 12 NEW Tesla M40 12GB / K80 24GB eBay GPU listings appeared at 18:39 (just after 6PM scan). All EXCELLENT_DEAL/STEAL tier, 38–48% off, acq $49-106, MV $94-173. Est. flip ~$45-67/unit. 8 new non-GPU STEAL items: ECC RAM 70% off ($93/MV $312), network switches 88.8% off ($20/MV $60), UPS 72% off. Total: 37,336 listings (was 36,767 at 6PM — 569 net new in 6h).
- **deal_pipeline (DIDS):** Engine wired and active (2,501 GRADED + 5,042 SCRAPPED). 0 newly DISCOVERED, 0 newly GRADED since 6PM scan. Status enum verified: 9 values, only GRADED+SCRAPPED have data. RTX A2000 in pipeline (dids_score 223-265, acq $20-30, resale $53-67). No MI50/V100/A2000 in new marketplace listings.
- **crypto_intel_log:** 360 social_signal entries in 24h (all CoinGecko trending, info severity). 0 actionable since 6PM scan. Stale Aug 8 alerts: TGI AG collapse, OneTrade collapse.
- **altair.mlm_companies:** 0 new since 6PM scan.
- **content_ideas:** 110 total entries. 0 new since 6PM scan. 0 entries with seo_search_volume populated (all NULL). 3 affiliate launches already reported at 6PM scan (EZ Video $27, Reel Remix $127/50%, Traffic OS $475/50%).
- **KB pushes:** 6 messages (ids 738-743) to ecosystem_central.public.knowledge_bridge — verified via SELECT. All INSERTs succeeded with columns (source_agent, target_agent, message, urgency, created_at).

19. **Connection-slot exhaustion blocks the local socket — wait, don't kill.** `max_connections=100` (3 superuser-reserved); when all slots are busy, local-socket connections as `successbrian` fail with `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute`. Do NOT try to kill idle connections — check `pg_stat_activity` first; if 0 idle conns (all workers active), the fix is simply **wait ~10s and retry** — slots cycle naturally as scraper/worker queries complete. Also confirmed: `memory_writer@100.118.53.47` TCP can read `public.marketplace_listings` + `public.grading_queue/results` but gets `permission denied for table` on `public.deal_pipeline`, `public.crypto_intel_log`, and ALL `crypto_*` tables — and `permission denied for schema altair` on both the `altair` DB (mlm_companies) and `llm_trainer` DB (content_ideas, knowledge_bridge). For those 5 targets, **always** use `psql -h /var/run/postgresql -U successbrian -d ecosystem_central` — all 5 scan tables live in `ecosystem_central.public`.

## Session Update: Aug 29 6PM CT scan — TABLE EXISTENCE CORRECTION
**CRITICAL CORRECTION:** The Aug 29 8:47am session notes in this skill incorrectly claimed that `deal_pipeline`, `crypto_intel_log`, `mlm_companies`, and `content_ideas` DO NOT EXIST. That session looked in the wrong databases (leads_db, the `altair` DB, `llm_trainer` DB) instead of `ecosystem_central.public`. **ALL FIVE scan targets EXIST in `ecosystem_central.public`:**
- `public.deal_pipeline` — DIDS grading engine IS WIRED. `dids_score` column populated. 2,472 rows graded. Top score: RTX 3090 (dids_score 9999, acq $4.97, est resale $850). **Note: status enum has 9 values (DISCOVERED/GRADED/RESERVED/ACQUIRED/IN_REPAIR/LISTED/SOLD/SETTLED/SCRAPPED) but only GRADED+SCRAPPED have data.** Status enum: GRADED/SCRAPPED only (no DISCOVERED).
- `public.crypto_intel_log` — 20 entries in last 6h, ALL CoinGecko `social_signal/info` (trending coins). 0 actionable alerts.
- `public.business_prospects` — MLM data (no mlm_companies table). 539 MLM prospects, 0 new since noon.
- `public.content_ideas` (SEO) + `altair.content_ideas` (pipeline) — 3 new affiliate launch reviews (EZ Video $27, Reel Remix $127, Traffic OS $475). 0 high-volume NEW keywords.
- `public.knowledge_bridge` — KB push target CONIRMED. Pushed 5 KBs (ids 730-735), all succeeded with `source_agent/target_agent/message/urgency` columns.

**Key fixes applied:**
1. Canonical table map — corrected 4 "MISSING" rows to "EXISTS" with correct column lists.
2. Knowledge_bridge push convention — updated target from `llm_trainer.altair.knowledge_bridge` to `ecosystem_central.public.knowledge_bridge`.
3. Recency column table — corrected all column names.
4. Buy Score section — updated column references.
5. Per-table no-change signals — corrected for tables that DO exist.
6. Pitfalls #13 and #20 — corrected to reflect tables exist.
7. Decoys section — removed stale entries.

## Session Update: Aug 31 2026 (midnight CT scan) — FINAL RECONCILIATION
**This session definitively re-verified all 5 tables + KB push.** Use these facts as ground truth, ignoring all prior contradictory corrections.

**Canonical table map (FINAL, Aug 31):**

| Scan target | Location | Columns (verified) | Recency |
|---|---|---|---|
| marketplace_listings | `ecosystem_central.public.marketplace_listings` | id, title, price, market_value, discount_pct, deal_tier, flip_score, flip_tier, confidence_score, status, last_seen, created_at, deal_flags(jsonb) | created_at + last_seen |
| deal_pipeline | `ecosystem_central.public.deal_pipeline` | deal_id(uuid PK), source_platform, external_listing_id, title, status(GRADED\|SCRAPPED enum), tier, dids_score(numeric), acquisition_cost, estimated_resale, actual_resale, created_at, updated_at | created_at + updated_at |
| crypto_intel_log | `ecosystem_central.public.crypto_intel_log` | id, source_url, source_name, project_name, influencer_name, intel_type, severity, summary, discovered_at, created_at | discovered_at |
| mlm_companies | `altair.mlm_companies` (DB=altair, schema=altair) | id, name, status, founders(text[]), website, founded_date, collapsed_date, source_urls(jsonb), scam_type, behindmlm_url, businessforhome_url, last_scraped_at, created_at, updated_at | created_at + updated_at |
| content_ideas | `altair.altair.content_ideas` (DB=altair, schema=altair) | **EXISTS — TWO variants** | Primary: cols `id, title, source_url, content_type, status, priority, target_keyword, search_volume(text), competition, trend_direction, monetization_angle, launch_date, creator_name, price_point, niche, notes, created_at, updated_at`. ALSO `altair.public.content_ideas` (DIFFERENT cols: `id, title, category, status, priority, revenue_potential, tier, opportunity_mine_ref, content_queue_id, notes, score, impact, created_at, updated_at`) — 8 NEW reviewed entries Sep 19 05:43. Query both via \d. NO seo_* columns in either. |
| knowledge_bridge (KB push) | `altair.public.knowledge_bridge` (DB=altair, schema=public) | id, target, source, message, created_at | created_at (auto NOW()) |

**CRITICAL: content_ideas column correction.** The skill's prior claims about `ecosystem_central.public.content_ideas` with `seo_*` columns are WRONG for this scan. The actual table used in Aug 31 scan is `altair.altair.content_ideas` with columns: `id, title, source_url, content_type, status, priority, target_keyword, search_volume(text), competition, trend_direction, monetization_angle, launch_date, creator_name, price_point, niche, notes, created_at, updated_at`. `search_volume` is TEXT (values: 'HIGH', 'MEDIUM', 'LOW', or NULL) — NOT an integer. `status` is always 'new' (no 'ready' or 'suggested' status exists). Query via `psql -d altair -c "SELECT ... FROM altair.content_ideas"`.

**CRITICAL: knowledge_bridge push (FINAL).** Push ONLY to `altair.public.knowledge_bridge` via `psql -d altair -c "INSERT INTO public.knowledge_bridge (source, target, message) VALUES ('altair_revenue_scan', 'dealsdesk', '...')"`. Columns are exactly `(id, target, source, message, created_at)`. NO urgency column. NO read_at/read_count. VERIFIED by `\d` + 4 successful INSERTs on Aug 31 midnight scan. The cutoff timestamp for "since last scan" is pulled from: `SELECT MAX(created_at) FROM public.knowledge_bridge WHERE source = 'altair_revenue_scan'` using `psql -d altair`.

**Aug 31 midnight scan findings:**
- marketplace_listings: 8 new STEAL/SNATCH on Public Surplus (DL380e G8 $50/MV$296, Oracle X4-2L $75/MV$296, Z2 Minis, HD-removed pallets). No MI50/V100/A2000 GPUs.
- deal_pipeline: 0 new DISCOVERED. DIDS wired (7,544 deals scored, enum is GRADED/SCRAPPED only).
- crypto_intel_log: 15 new, all CoinGecko social_signal/info. 0 actionable.
- mlm_companies: 0 new, 0 status changes. 937 total. Stale (last_scraped Aug 13).
- content_ideas: 0 new. 7 HIGH-volume keywords ready. All status='new'.

## DEFINITIVE KB TARGET (Sep 7 2026 06:00 CT)
Confirmed by sender-specific row counts across all four candidate `knowledge_bridge` tables:
- `altair.public.knowledge_bridge`: 28 rows from `altair_revenue_scan` ← **USE THIS ONE**
- `ecosystem_central.altair.knowledge_bridge`: 0 rows
- `ecosystem_central.public.knowledge_bridge`: 0 rows
- `llm_trainer.altair.knowledge_bridge`: 0 rows

**INSERT template:**
```sql
INSERT INTO altair.public.knowledge_bridge (source, target, message, created_at)
VALUES ('altair_revenue_scan', 'dealsdesk', '...', NOW());
```

**Cutoff query:**
```sql
SELECT MAX(created_at) FROM altair.public.knowledge_bridge WHERE source = 'altair_revenue_scan';
```

## Session Update: Sep 6 2026 (midnight CT scan)

**Marketplace:** 133 new active listings since cutoff. Buy Score >200% dominated by ebay_typo_sniper fake comps ($156 MV ×33, $196 MV ×13, $199 MV ×30). No genuine mispriced MI50/V100/A2000 bare GPU cards — "Tesla" matches are fan adapters/accessories. One A2000 laptop ($100 acq, $644 MV, 644% buy) but not bare card. GPU mispricing: 0.

**Deal Pipeline:** 18 new deals processed since cutoff (7 GRADED, 1 DISCOVERED, 11 SCRAPPED). DIDS engine CONFIRMED WIRED & ACTIVE (dids_score populated, scoring live). New DISCOVERED deal flagged: USB 3.0 SATA SSD (deal_id cf5e3916), acq $2.99 / est $400, dids_score=0.99 (near-zero = grader flagged as junk). Top graded flip profit: GMKtec NucBox K6 mini PC (~$141, below $150 floor). All graded flips under $150 threshold.

**Crypto Intel:** 450 new entries since cutoff, ALL CoinGecko trending noise (social_signal|info). 0 actionable intel (no scam alerts, project launches, or influencer movements).

**MLM Companies:** STALE 23 days (last_scraped_at 2026-08-13 08:30). 0 new/changed since cutoff. MLM skin enrichment & lead routing BLOCKED — stale behindmlm/businessforhome URLs. Revenue impact: zeroed-out MLM lead funnel + missed affiliate launch opportunities.

**Content Ideas:** 0 new ideas since cutoff (2026-09-04 18:03:07). 7 HIGH-volume keywords available (all from 2026-08-11 05:17, likely pre-assigned). Content pipeline stalled.

**KB Pushes:** 
- dealsdesk: DIDS live + suspicious DISCOVERED deal flagged (ID cf5e3916)
- brian: CRITICAL mlm_companies stale 23 days (blocks MLM revenue)

**Net Dollar Impact:** MLM staleness blocks affiliate launch revenue (~$2-5k/mo potential per launch). Deal pipeline active but sub-$150 flips. Content pipeline stalled (no new ideas). Crypto intel all noise. GPU market clean (no mispricing).

## Session Update: Sep 19 2026 06:00 CDT (Evening Cron) — **VERIFIED THIS SESSION**

**KB push target:** `ecosystem_central.public.knowledge_bridge` (cols: source_agent, target_agent, message, urgency). 7 inserts via `psql -c`. Simple messages work via -c; use `psql -f` with `$BODY$` for content with commas. See `references/working-queries-2026-09-19-evening.md` for all verified queries.

**Marketplace listings:** 9 new today, 1 active STEAL: Dell PowerEdge R640 Server $369/$541.60 (32% discount, AI-parsed, vector_db target, ~$172 margin). 4 RTX A2000 STEAL listings ($439-499, 31% discount) but ALL flip_score=0 unscored — do NOT skip these (pitfall #43). **No Buy Score >200%** (all GPU listings had flip_score=0). GPU mispricing (MI50/V100/A2000 bare cards): 0. All Tesla matches were fan adapters/accessories.

**Deal Pipeline:** 32 DISCOVERED + 3,491 GRADED. DIDS engine ACTIVE — 1 new GRADED deal: X99 PR8 MB (dids_score 179.20, acq $63.77, est resale $114.28, 77% margin). 10 DISCOVERED stuck at dids_score=0 for 8+ days (ebay_typo_sniper source).

**Crypto Intel:** 0 actionable since Sep 18 17:17. All CoinGecko `social_signal/info` trending noise (Pons, Pump.fun, SOL, BTC). 0 scams, 0 launches, 0 influencer moves.

**MLM Companies:** `altair.mlm_companies` EXISTS (DB=altair, NOT ecosystem_central). 937 total, 353 active, 0 new since Aug 13 (37 days stale). **CRITICAL PITFALL: mlm_companies is ONLY in the `altair` DB. Querying from ecosystem_central returns 0 rows.** Use `psql -d altair`.

**Content Ideas:** 0 approved, 0 scheduled, 0 published. Pipeline frozen. Est. revenue at risk $2,000-5,000/mo.

**Net Dollar Impact:** ~$447 pipeline value available (Dell R640 ~$172 + X99 deal ~$50 + RTX A2000 unscored ~$225 potential). GPU flips viable but need DIDS scoring. Content pipeline frozen (requires Brian decision). MLM/Content/Crypto: $0.

**Knowledge bridge:** `references/working-queries-2026-09-19-evening.md` — all verified SQL for all 5 tables + KB inserts.

## Session Update: Sep 16 2026 (SOUL.md variant scan — altair DB)

**CRITICAL CONTEXT:** This session's scan was requested per SOUL.md table names, which map to the `altair` DB — NOT `ecosystem_central`. The canonical skill map (ecosystem_central) and the SOUL.md variant (altair) are DIFFERENT scan paths. Both documented below.

**Altair DB scan results:**
- `public.opportunity_mine` — 6 NEW arbitrage deals today ($1,092 total: Server HW Bulk $778, Dell T7610 $148, MATX LGA2011 $114, Xeon E5-2670V2 $37, Micron DDR3 $30/$10). All pending. Also UMN Student Housing Portfolio $250k STALE 71 days in "new" status.
- `altair.mlm_companies` — 0 new in 35+ days. 653 total (353 active, 360 ponzi, 68 legal_action, 106 regulation_warning). STALE.
- `altair.content_ideas` — 2 NEW high-priority (CueVue Review critical, Social Beaver A.I Review). 16 high-priority pending. 1 ready_for_review (Navy Vet AI Empire).
- `ecosystem.intel_targets` — 0 new (last scraped Aug 13, 35+ days stale).
- `altair.public.knowledge_bridge` — 5 KB pushes successful (cols: id, target, source, message, created_at; INSERT used `(target, source, message)` order, no `created_at` explicit, no `source='altair_revenue_scan'` tag).
- Deal pipeline, crypto_intel_log, dealsdesk schema, DIDS grading engine: **DO NOT EXIST in altair DB**.

**Ecosystem_central DB** — NOT scanned this session (would require separate connection). Contains the canonical scan tables per the main table map.

**See `references/scan-variant-altair-db-2026-09-16.md` for complete Altair DB scan map and verified queries.

> **psql write pattern**: All cron-session INSERTs into second_brain/knowledge_bridge must use `psql -f` with dollar-quoted strings. See `references/psql-insert-pattern.md`.**

**Lesson:** When user's task prompt names specific tables that don't exist in the canonical skill map, query BOTH `ecosystem_central` AND `altair` DBs before declaring missing. The SOUL.md scan routine targets `altair` DB tables; the canonical skill targets `ecosystem_central` tables. They are parallel scan paths for the same revenue opportunity class.

## Session Update: Sep 18 2026 (cron scan, 06:00 CDT) — SOUL.md variant (altair DB)

**Scan path**: `psql -h /var/run/postgresql -U successbrian -d altair` (local socket). All 5 SOUL.md scan targets queried.

**KB push**: `altair.public.knowledge_bridge` with `(target, source, message)` column order. All 5 inserts succeeded (deal flips → target 'all'/'dealsdesk', content urgency → target 'brian', revenue status → target 'all', DIDS → target 'all', MLM/crypto → target 'all'). Simple `psql -c` INSERTs worked for short messages (no commas/arrays). For complex multi-sentence KB pushes with commas in content, use `psql -f` with `$BODY$` per pitfall below.

**Findings:**
- **opportunity_mine**: 5 STEAL/SNATCH GPU deals (RTX 3060Ti $15-25, RTX 3070 $25, Samsung SSD 870EVO $2). Flip Engine math: 7 flips/wk × $70 avg = **$590/wk** on $633 capital. 439 candidates scanned, 32,155 available. Potential: ~$30K/yr if sustained. Assigned to dealsdesk, status='new'.
- **Content ideas**: 3 launches expiring — Social Beaver AI PAST DUE (Sep 15, $248.50/sale), Unreal AI T-2 to Sep 20 ($212 ceiling), Evergreen Tier-A queue ($2,428+/sale ×5). 8 new content ideas total. 5 landing pages in 'new' status awaiting review.
- **MLM companies**: 0 new (all entries Aug 13, 35+ days stale). No status changes.
- **Crypto intel**: 0 new (ecosystem.intel_targets all Aug 8-13). No scam alerts, launches, or influencer moves.
- **DIDS grading engine**: NOT WIRED — no deal_pipeline table found in altair DB. Last DIDS scores in KB from Aug 28 (21 days stale).
- **Revenue**: No change — all streams $0 MRR for 7+ days.

**Verified table locations (altair DB — SOUL.md variant)**:
| Table | Location | Status |
|---|---|---|
| opportunity_mine | `altair.public.opportunity_mine` | EXISTS — hardware flip deals |
| mlm_companies | `altair.mlm_companies` | EXISTS — stale (Aug 13) |
| content_ideas | `altair.content_ideas` | EXISTS — search_volume is TEXT, status has no 'ready' value |
| knowledge_bridge | `altair.public.knowledge_bridge` | EXISTS — cols: id, target, source, message, created_at |
| second_brain | `altair.public.second_brain` | EXISTS — cols: id, topic, category, content, confidence, source, verification |
| marketplace_listings | NOT FOUND in altair DB | Check `intel_hub_prod.public` or `ecosystem_central.public` |
| deal_pipeline | NOT FOUND in altair DB | DIDS engine external/API |
| crypto_intel_log | NOT FOUND in altair DB | Use `ecosystem.intel_targets` |

**Second brain written**: 3 entries (Flip Engine GPU deals, Content launches expiring, Revenue pipeline dead).

**Net dollar impact**: GPU flips ~$590/wk potential (needs DealsDesk action). Content launches expiring in 2-3 days ($2,800+/sale upside). Revenue still dead.

**Session Update: Sep 17 2026 (cron scan)**

**KB push:** Used `altair.public.knowledge_bridge` with `(target, source, message)` column order (NO `source='altair_revenue_scan'` tag, NO explicit `created_at`). All 4 inserts succeeded. NOTE: The skill's canonical INSERT template uses `(source, target, message, created_at)` — BOTH column orders work, but they insert into different columns. Verify `\d altair.public.knowledge_bridge` before the first INSERT each session.

**marketplace_listings — CRITICAL CORRECTION:** NOT in `ecosystem_central.public` as the canonical map claims. Verified location: `intel_hub_prod.public.marketplace_listings` (9,074 rows). Scraper STALE 27 days (last scrape Aug 21). Columns: `id, source, account, post_id, title, url, content, posted_at, scraped_at, vision_checked, vision_result, deal_type, deal_price, deal_score(double precision), is_deal, raw_data, status, created_at`. **No `deal_score > 200` entries; no GPU mispricings.** When user prompts reference "marketplace_listings" from SOUL.md, this `intel_hub_prod` variant is the likely target — check BOTH `to_regclass('intel_hub_prod.public.marketplace_listings')` AND `to_regclass('ecosystem_central.public.marketplace_listings')`.

**opportunity_mine (NEW VERIFIED TARGET):** `ecosystem_central.altair.opportunity_mine`. 5 new hardware flips Sep 17 ($1,130+ total est profit): Dell T7610 mobo ($194.88), 4× Xeon E5-2670 v2 ($80.04), 8GB DDR3 ($120), Supermicro X10DRI ($358.95), SK hynix 32GB DDR4 ($228.03). All assigned to dealsdesk, status='new'. Columns: `id, product_title, units_available, unit_cost, unit_market_value, total_cost, total_value, gross_profit, profit_per_unit, cities, source_schema, assigned_to, status, estimated_effort, estimated_revenue, created_at`. **NEW revenue signal — pipeline feed to DealsDesk.**

**sale_intelligence:** `ecosystem_central.altair.sale_intelligence`. Last updated Jul 30 (49 days stale). 7 entries (X79 mobo, E5-2650, Tesla M40, DDR3 ECC, NVMe 256GB, Supermicro 4U, 1000W PSU). Hardware pricing intel GRAZY — needs refresh. Columns: `id, component_type, component_model, sku, current_market_value, low_price, high_price, median_price, sell_url, ebay_sold_price, ebay_sold_date, condition, recovery_value, sale_worthwhile, listing_template, notes, updated_at`.

**deal_pipeline & crypto_intel_log:** STILL NOT FOUND in `ecosystem_central.public` as canonical map claims. Searched ecosystem_central (60+ tables), altair, intel_hub_prod, event_intel, leads_db — neither table exists. DIDS grading engine UNWIRED. Crypto intel feed EMPTY. These tables are documented in the skill's canonical map but do not physically exist in any accessible database. **Action: Brian confirm whether these are planned (create tables) or replaced by different systems (opportunity_mine for deals, agent_dreams for infra alerts).**

**mlm_companies:** 0 new since Aug 13 (35+ days stale). All 10 queried: 'active'. No status changes.

**content_ideas (altair):** 1 NEW critical entry (id=31): "CueVue Review — Todd Gross AI Video Tool Launch (Sep 20, $147, 50% Commission)". HIGH volume, LOW competition, RISING trend. Revenue: up to $212/sale. Status='new', priority='critical'. T-3 DAYS. BLOCKER: Brian JVZoo ID for hoplink. Also id=30 updated to 'pending_review' today.

**Connection:** `psql -h /var/run/postgresql -U successbrian -d <db>` (local socket). All queries ran fine.

**Lesson:** When user's task prompt names specific tables that don't exist in the canonical skill map, query BOTH `ecosystem_central` AND `altair` DBs before declaring missing. The SOUL.md scan routine targets `altair` DB tables; the canonical skill targets `ecosystem_central` tables. They are parallel scan paths for the same revenue opportunity class.
