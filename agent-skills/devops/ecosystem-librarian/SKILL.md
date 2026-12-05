---
name: llm-training-pipeline
description: Master reference for the 30-model Gemma 4 12B fine-tuning architecture — data sources, extraction patterns, hardware roadmap.
---

# LLM Training Data Pipeline

Master reference for the 30-model fine-tuning architecture on Gemma 4 12B.

## Database

- DB: `llm_trainer` on local Postgres (`/var/run/postgresql`, user `successbrian`)
- Schema: `altair`
- Tables: `models` (registry), `gemma4_training` (examples — **6,175 rows in `altair.gemma4_training`**, all `used_in_training=false`), `training_runs` (experiments)
- **Training data status (Aug 13):** 0 of 16 planned QLoRA adapters trained. `penny:latest` is base Qwen 2.5 7B Q6_K (no LoRA merged). **CORRECTION: `altair.gemma4_training` has 6,175 rows (NOT empty).** The Aug 10 "0 rows" finding checked the wrong table (`public.gemma4_training`); the real corpus is `altair.gemma4_training` in the llm_trainer DB (local). Categories: infrastructure 1,727 / lead_generation 1,049 / lead_intel 848 / enrichment 756 / troubleshooting 545. This is agent-behavior data (tool-use orchestration), NOT extraction data — feeds the new Penny-AgentReasoning adapter idea.
- Training data on disk: Instagram pipeline (43K JSONL, idle 8 weeks), enrichment task records (6.44M pending, auto-labelable), Dallas seed scripts (108+ files, 22 categories, regenerating daily), Oliabo scoring rules (340 lines, structured). New since Aug 14: wellness-directory email-discovery triad in `~/oliabo/` (hunter.py SearXNG dorking / find_emails.py name-targeted / guess_sites.py domain guessing over MassageBook/HealthProfs/Yoga Cabana), `people.prospect_scores` (10,228) + `people.invite_queue` (82,507) from `oliabo_daily_scheduler.py`, `content_ideas` (30 structured rows with seo_score + blog_lead_score). Also includes the Tracey Biller slow scraper script (`thatsthem_slow_scraper.py`) which extracts phone-only leads from Tracey Biller sources (Hawaii, hot list, nutrition networkers).
- Penny/Morpheus QLoRA adapter plan: `/home/successbrian/QLORA_TRAINING_PLAN.md` — 16+ planned adapters. Latest scan (Sep 2) appended to that file — see `references/training-scan-sep2.md` for the metrics delta and four new DBs (event_intel, waterheater_db, enrichment, business_intelligence). New labeled corpora: `people.resources` (6,569 lead-source catalog, 738 messy resource_type labels → Penny-SourceRanker + Penny-ResourceTypeNormalizer), `people.urls` (25,118 person→URL attribution → Penny-URLClassifier, the missing link layer for ContactFusion), `people.insert_queue` (9,255 inbound → Penny-PersonNormalizer/DedupRouter), `llm_trainer.altair.research_insights` (184 → Penny-ResearchSynthesizer). ⚠️ `waterheater_db` leads are SYNTHETIC ("Generated lead… survey_gen") — do NOT train. `business_intelligence` DB is permission-denied (mavity_scout-owned) — get access. ⚠️ **Training execution is now the bottleneck, not data** — last adapter trained was `penny:latest` ~Aug 8; no new QLoRA run since (last logged run = failed Altair brain Jul 4). Recommend scheduling Penny-SourceRanker + Penny-URLClassifier on Node Echo RTX 3060. Headline: `people.prospect_evaluations` (21,917, 100% complete signal→report pairs) is the cleanest labeled reasoning corpus yet; `prospect_scores` (20,789) now carries temperature cold/warm/hot labels. ⚠️ Schema correction: `mlm_companies` (937, NOT the 1,751 the plan claimed) lives in the `altair` DB's `altair` schema, not `public` — see methodology reference's "three-way altair scope" pitfall. Newest signals: engagement ground truth now compounding (email_tracking bounced 513/opened 46/replied 3 + new engagement tables email_social_tracker 12K/invitation_tracking 2K/conversations 350) → Penny-EmailSendRouter is #1 revenue-impact; `money_flow_api` + `inference_router.py` landed as new training targets. **Penny-QualityGate** recommended first (reproduce the `pipeline.data_quality_report` USEFUL/JUNK judgment at extraction time — the scan *measured* 85% of extracted leads are junk, avg 2.2/10), then **Penny-EmailDeobfuscator** (reverse `hehe`-delimiter + `\u002f`/`\u003e` URL-encoding corruption confirmed in live DDG output). New data sources since Aug 14: `pipeline.data_quality_report` (auto-labeled quality corpus via `data_quality_scout.py` 6h timer), the DDG harvest pipeline (`oliabo_leads/ddg_*.py` — DuckDuckGo `ddgs` backend as a SearXNG alternative), and `gemini_enrichment_worker.py` (Gemini 3.5 Flash free-tier offload of `qwen2.5_task`). Bottleneck chain moved again: extraction → enrichment → email → SMS → **quality**. See `references/training-scan-methodology.md` for the reproducible scan method.
- **Key pattern — code-first, then QLoRA:** ship the pipeline as Python rules first, then extract those rules as QLoRA training data. Scripts ARE the training spec — `oliabo_lead_scoring.py`→Penny-MLMFunnel, `oliabo_prospect_evaluator.py`→Morpheus-ScoutRouter, `oliabo_daily_scheduler.py`→Morpheus-OutreachScheduler, `hunter.py`/`guess_sites.py`→Penny-EmailDiscovery. Porting to (input→output) pairs is near-trivial and the pipeline self-labels as it runs.

## Aug 19 #2 findings (same-day follow-up scan)

- **CRITICAL correction:** `data_quality_report` is NOT compounding at 80/day — it stalled at 1
  row (20 samples). `data_quality_scout.py` filters `source LIKE 'searxng:%'` but the live source
  distribution moved to `people_discovery_swarm` (57K/48h) + geo scouts + `credit-scout`. The
  self-labeling premise for Penny-QualityGate is blocked until the filter is widened. See the
  methodology reference's "stale sampler filter" pitfall.
- **Four massive untapped corpora (people_unified, zero data engineering):** `people.personal_connections`
  = **9.6M** edges (relationship graph) · `public.tmp_trafficstreemz_candidates`/`_scores` = **4.7M×2** ·
  `people.pending_evaluations` = **152K** · plus `search_discoveries` 315K, `verified_profile_map` 308K,
  `zoom_campaign_emails` 216K. → new adapters Morpheus-RelationshipMapper (9.6M graph), Penny-TrafficStreemzScorer
  (4.7M), Penny-EvaluationRouter (152K).
- **Penny-RegistryEnum (HIGH, structural junk fix):** `npi_enum.py` proves authoritative-registry
  enumeration (NPI API → licensed/credentialed real people) as the *antidote* to the 85% web-scrape junk.
- **Base-model drift:** 7 new local Ollama models — `nemotron-3-nano` (31.6B, nemotron_h_moe),
  `aya-expanse:32b`, `deepseek-r1:32b`, `qwen2.5-coder:32b`, `glm4:9b`, `gemma4:e2b/e4b/26b/31b`,
  `llama3.3:70b`. `qwen3.6-batch:35b-a3b` already logged 17.9K production tasks — the "future scaling"
  MoE tier is live on existing nodes; the plan's Target Model section is stale.

## Model Registry

[30 models — content unchanged]

## Daily Rhythm (Jul 5, 2026)

**Deepnight (2am-6am Mon-Fri):** Brian sleeping. System unleashed.
- 2am, 3am, 5am: Meghan mechanical dream (data gathering, scoring)
- 4am: Meghan LLM money evaluation (Sonic / qwen-a3b)
- See `devops/meghan-ceo-dream-cycle` skill for full architecture

## Cron Jobs (Altair's monitoring fleet)

| Job ID | Name | Schedule | What |
|--------|------|----------|------|
| 39ddeaec7092 | altair-training-watchdog | */10 * * * * | Silent pulse, crash alert <10 min |
| 5383592a2776 | altair-training-status | 0 */2 * * * | Training progress report |
| fbc354d859b4 | altair-librarian-loop | */30 * * * * | Ecosystem scan, mode switching |
| 15688fb5e51c | altair-crew2-deep-check | 0 10,14 * * 1-5 | LLM auto-resolve during Crew 2 |
| 66e8d61a1091 | altair-daily-bus-report | 30 16 * * 1-5 | Afternoon bus report |
| 02bb7969957b | altair-morning-bus-report | 30 6 * * 1-5 | Morning bus report |
| cff048546af0 | meghan-ceo-dream-mechanical | 0 2,3,5 * * 1-5 | Mechanical: data gathering, scoring |
| 7a2718f4df7b | meghan-money-evaluation | 0 4 * * 1-5 | LLM: deep money reasoning |

## Key Scripts

| Script | Purpose |
|--------|---------|
| `~/.hermes/profiles/altair/scripts/training_watchdog.py` | Silent when healthy, alerts on crash |
| `~/.hermes/profiles/altair/scripts/librarian_check.py` | 30-min scan with Crew2/deepnight/off-hours modes |
| `~/.hermes/profiles/altair/scripts/track_accomplishments.py` | Records what agents actually DID today |
| `~/.hermes/profiles/altair/scripts/recover_training.py` | Auto-checkpoint recovery |
| `~/.hermes/profiles/altair/scripts/daily_flips.py` | Daily top flips from marketplace_listings |
| `~/.openclaw/workspace/housekeeper/meghan_ceo_dream.py` | 5-phase CEO dream cycle |
