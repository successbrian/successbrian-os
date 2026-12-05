---
name: ecosystem-training-review
description: >
  Scan ecosystem for QLoRA training ideas.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Training Review

> Trigger: When reviewing QLoRA/model-fleet training opportunities for Penny, Morpheus, or other named models. Per SOUL.md daily self-improvement mandate: "Discover → Decide → Build → Verify → Repeat." This is a recurring class of work, not a one-off.

## Purpose
Find new training data sources, adapter ideas, use cases, and patterns that improve model quality. Update `QLORA_TRAINING_PLAN.md` with findings.

## Methodology (in order)

1. **Read current plan** — `/home/successbrian/QLORA_TRAINING_PLAN.md` (know what's already queued)
2. **Scan second_brain (altair schema)** — `psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT topic, category, content, tags FROM public.second_brain WHERE created_at > '[last scan date]' ORDER BY created_at DESC LIMIT 30;"` — look for training, adapter, model, Penny, Morpheus entries. **NOTE: second_brain is in altair DB, public schema, NOT ecosystem_central.**
3. **Scan QLoRA blueprint registry** — `psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT * FROM qlora_training_plans ORDER BY updated_at DESC;"` — **CRITICAL: blueprints with status='planned' for 3+ days = execution gap, not planning gap.** Check that training has actually STARTED (look for training runs, model outputs, or status changes), not just that plans exist.
4. **Scan agent_dreams** — `psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT agent, title, content, created_at FROM public.agent_dreams WHERE created_at > NOW() - INTERVAL '24 hours' ORDER BY created_at DESC LIMIT 15;"` — agent overnight findings contain freshest pipeline yields, source health, and revenue signals.
5. **Scan knowledge_bridge** — `psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT target, source, message, created_at FROM public.knowledge_bridge WHERE target IN ('altair','all') AND created_at > NOW() - INTERVAL '6 hours' ORDER BY created_at DESC LIMIT 15;"` — cross-agent messages contain per-method yield rates and dead-source confirmations.
6. **Check data growth** — COUNT the key tables vs last scan: `entity_harvest`, `social_profiles`, `personal_connections`, `urls`, `resources`, `extracted_items`, `free_model_offers`, `raw_fragments`, `insert_queue`, `mlm_leads`, `thread_snippets`, `keyword_inventory`, `marketplace_listings` (graded), `tasks` (msv_enrich pending/completed)
7. **Scan daily memory** — Read `memory/YYYY-MM-DD.md` for today + yesterday (find new data sources, pipeline changes, blocks)
8. **Scan AnythingLLM digest** — `/home/successbrian/memory/anythingllm-digest-YYYY-MM-DD.md` (model fleet status, Vera training data count, agent counts)
9. **Identify new adapters** — For each new data source: what classification/extraction/normalization task could be trained? Map to Penny (Qwen 2.5 7B, extraction) or Morpheus (Qwen 2.5 14B, deep analysis)
10. **Classify by hardware** — Node Echo RTX 3060 (12GB) vs K11 Alpha RX 780M (16GB)
11. **Update training plan** — Append new scan section with data sources table, adapter ideas table, key patterns, updated priority list
12. **Write back** — daily memory, agent_dreams, knowledge_bridge (target='all'), second_brain entry

## Key Data Sources to Track

> Detailed table counts and growth metrics for the latest scan: see `references/sep16-scan-data.md` and `references/sep17-scan-data.md` (updated each scan).

| Table | What it tells us | Training adapter signal |
|-------|------------------|------------------------|
| `entity_harvest` | Entity extraction volume (phones, companies, emails) | Penny-EntityExtractor growth |
| `social_profiles` | Platform variant count = normalization complexity | Penny-SocialPlatformNormalizer priority |
| `raw_fragments` | Junk at ingestion gate | Penny-NameValidator binary classifier |
| `free_model_offers` | Model intelligence corpus size | Morpheus-ModelScout |
| `insert_queue` | Empty = quality focus; non-empty = volume focus | Penny-PersonNormalizer priority |
| `prospect_evaluations` | Signal→report synthesis quality | Penny-EvalReasoning |
| `anythingllm-digest` | Model training counts (Vera vs Altair examples) | Fine-tuning urgency |
| `second_brain` | New blueprints (e.g. hallucination suppression) | QLoRA training ideas |
| `agent_dreams` | Per-method yield rates, dead-source confirmations, revenue assessments | SourceHealthClassifier, EnrichmentYieldPredictor |
| `knowledge_bridge` | Cross-agent per-method yields, explicit failure modes | SourceHealthClassifier, EnrichmentYieldPredictor |
| `marketplace_listings` (graded) | Labeled deal quality data (tiers, flip_scores) | Penny-DealScorer |
| `people.emails` | NULL holehe_status counts, valid email counts | ContactVerificationPredictor |
| `people.tasks` | msv_enrich pending vs in_progress ratios | EnrichmentQueueHealthClassifier |
| `public.monitoring_system_health` | Stale tasks, dropped tables, cron gaps | SystemHealthClassifier |
| `public.content_queue` | Ready vs draft vs published content | ContentReadinessClassifier |
| `ecosystem_central.qlora_training_plans` | **7 complete blueprints, all status='planned' since Sep 15** | **QLoRA blueprint registry — check for EXECUTION GAP (planned ≠ started)** |
| `ecosystem_central.penny_task_queue` | **Schema confirmed (task_type, payload, context_size, priority, status, worker_id, result) but 0 rows** | **Penny-TaskRouter — process-tracing modality when populated** |
| `ecosystem_central.sbostasks` | SBOS task structure reference | TaskRouter training schema template |
| `ecosystem_central.vp_training_needs` | Empty table (0 rows) | Future VP training needs tracking |

## Hardware Routing

**Node Echo RTX 3060 (12GB):** Normalizers, classifiers, routers, extractors that fit in 12GB. Sequential training. Examples: PlatformNormalizer, NameValidator, URLClassifier, CrawlOptimizer, DomainValuator, QueryOptimizer.

**K11 Alpha RX 780M (16GB):** Larger models, QLoRA via Unsloth, deal scoring, entity extraction. Examples: DealScorer, HardwareSpecExtractor, FreeModelScout, EntityExtractor, MLMLeadClassifier.

**Penny-HallucinationSuppressor requires K11 Alpha** — QLoRA via Unsloth needs GPU. Uses 500-1000 JSONL pairs, 30-40% NEGATIVE examples (target=`[]`/`no_data_found`). Trains Penny to reward empty output. **TRAIN FIRST** — it upgrades every other adapter.

## Priority Patterns

1. **Blueprints exist ≠ training started** — `ecosystem_central.qlora_training_plans` has 7 complete specs (model + task + dataset + negative % + priority) all status='planned' since Sep 15. **The critical path blocker is execution, not planning.** Every scan must check whether training has actually STARTED (look for training runs, model outputs, or status changes). A scan that only confirms blueprints exist has not verified progress.
2. **Quality gates first** — Hallucination suppression, validation adapters. Without these, all downstream adapters inherit noise.
3. **Prerequisites before classifiers** — Normalizers before classifiers that depend on clean labels.
4. **Labeled data over unlabeled** — Prioritize adapters with clear training labels (e.g. DIDS grading, prospect_evaluations) over raw data volume.
5. **Growing tables over static** — Prioritize data that compounds daily (entity_harvest, social_profiles, personal_connections).
6. **Source-health before crawl budget** — When a source shows explicit failure modes (403, 401, saturation, bot-detection, permission denied), train a SourceHealthClassifier before spending compute. Dead sources should be classified, not crawled.
7. **Routing failures before contact quality** — When main records contain data but junction tables are empty, train a ContactRoutingValidator before any contact-quality adapter.
8. **Pipeline-state before queue depth** — A queue with 2M+ pending and 0 in_progress is STALLED, not slow. Train a queue-health classifier to distinguish these states.
9. **Model tiering drives hardware** — MiniCPM5-2B (small, fast, CPU/Ollama-capable) → Qwen 2.5 7B (mid, Node Echo 12GB) → Qwen 2.5 14B (high-complexity scoring, K11 Alpha 16GB). Match adapter complexity to model size before scheduling.
10. **Process-tracing data over static snapshots** — `penny_task_queue` (task_type → worker_id → result chains) trains routing and decision patterns, not just classification. Prioritize when populated.
11. **Execution-gap patterns are trainable** — The gap between "ready" and "done" (848 deals graded + 5 LPs ready + 17 verified deals → $0 revenue; 110 content pieces ready → 0 published in 37 days) is a learnable classifier. Train Penny-ExecutionGapDetector to escalate blockers instead of producing orphan outputs.

## New Adapter Classes (Sep 18 Scan)

**Penny-TaskRouter** — Route Penny tasks to optimal worker by type/size/priority. Training data: `ecosystem_central.penny_task_queue` schema (task_type, payload JSONB, context_size, priority, status, worker_id, result JSONB). Schema confirmed, 0 rows — needs population before training. Teaches process-tracing (task → routing → result chains), not just classification. **Node Echo RTX 3060 (12GB).**

**Penny-ExecutionGapDetector** — Detect gap between "graded/ready" and "executed/sold." Training data: second_brain entries (848 deals graded + 5 LPs + 17 verified → $0 revenue; 110 content ready → 0 published; 5/5 action items FAILED Sep 18). Classifies "ready" vs "blocked" vs "dead" pipeline stages. **Node Echo RTX 3060 (12GB).**

**QLoRA lead-tagging adapter** — Multi-label campaign-topic association (Oliabo, Got Backup, RE, health, crypto, AI, life insurance, budget). First MiniCPM5-2B model in the fleet — smaller/faster than Qwen 2.5 7B adapters. 35-40% negative examples, ≥98% held-out threshold. **Node Echo or CPU/Ollama.**

**Morpheus deal-quality-scoring** — Score deal quality with grade + confidence beyond binary triage. QLoRA on Qwen 2.5 14B. **K11 Alpha RX 780M (16GB).**

**Morpheus lead-quality-scoring** — Rank/grade leads for outreach priority (not just tag). QLoRA on Qwen 2.5 14B. **K11 Alpha RX 780M (16GB).**

## Sep 17 Scan Highlights (New Class of Signals)

**New data sources discovered:** `public.agent_dreams` (per-method yield rates, dead-source confirmations), `public.knowledge_bridge` (cross-agent failure modes), `public.monitoring_system_health` (cascading infrastructure failures), `public.content_queue` (ready vs draft vs published), `people.emails` (verification gap), `people.tasks` (queue state).

**New adapter class:** **SourceHealthClassifier** — classify whether a lead source is worth crawling before spending compute. Train on explicit failure modes from knowledge_bridge + agent_dreams.

**New adapter class:** **EnrichmentYieldPredictor** — predict which enrichment method produces contacts vs metadata before calling it. Train on per-method yield rates (GitHub commit 7.3%, HN about-field 2.6%, Ollama 100%/0%, all others 0%).

**New adapter class:** **ContactRoutingValidator** — detect when enrichment writes reach main records but not junction tables (people.emails/phones/addresses empty despite main records having data).

**New adapter class:** **EnrichmentQueueHealthClassifier** — distinguish STALLED vs SLOW vs OK from queue metrics (msv_enrich 2.28M pending / 0 in_progress).

**New adapter class:** **ContentReadinessClassifier** — classify ready-to-publish vs draft/frozen content (110 ready, 12 drafts, 0 published in 37 days).

**New adapter class:** **SystemHealthClassifier** — detect cascading infrastructure failure patterns (29 stale critical tasks, 4 dropped monitoring tables, 2h17m cron gap).

**New adapter class:** **ContactVerificationPredictor** — predict which emails are worth verifying from acquisition metadata (8M emails, 4.6M with NULL holehe_status, 143 valid).

**Hardware routing (Sep 17):** All new Sep 17 adapters fit on Node Echo RTX 3060 (12GB) sequentially. Penny-HallucinationSuppressor, Penny-DealScorer, Penny-EntityExtractor, Morpheus-ModelScout, and Morpheus-ContactFusion remain on K11 Alpha RX 780M (16GB).

**Hardware routing (Sep 18):** Model tiering is now formally defined. **MiniCPM5-2B** (lead-tagging) runs on Node Echo or CPU/Ollama. **Qwen 2.5 7B** adapters (zero-hallucination-extraction, deal-triage, lead-normalization, spam-detection) run on Node Echo (12GB) or K11 Alpha (16GB). **Qwen 2.5 14B** adapters (deal-quality-scoring, lead-quality-scoring) require K11 Alpha (16GB). Sequential training on each GPU.

## Common Pitfalls

- **Blueprints exist ≠ training started** — `ecosystem_central.qlora_training_plans` has 7 complete specs all status='planned' since Sep 15. A scan that confirms blueprints but doesn't verify training has STARTED has not verified progress. Check for training runs, model outputs, or status changes.
- **Don't trust a single balance/source** — DeepSeek balance has been reported as $48.70, $44.10, $42.83, and NEGATIVE across sources. Always cross-reference `llm_fallback_catalog.json` + live API + second_brain. Flag conflicts to Brian.
- **Insert queue empty ≠ pipeline healthy** — It means quality focus shifts from volume to validation. Update priority accordingly.
- **Vera training count is always low** — Track it each scan (was 20 vs Altair's 2775 as of Sep 16). If it hasn't grown, flag.
- **Never train on synthetic data** — `waterheater_db` and similar synthetic tables are schema templates only (per Brian's standing rule).
- **Training runs local** — all training runs on Ollama (free) or K11 Alpha hardware. (The old DeepSeek-balance halt rule is retired: DeepSeek cloud removed 2026-12-05.)
- **Content pipeline freeze is a pattern, not a one-off** — 22 content items, 5 ready_for_review, 17 draft, 0 published in 37 days (Sep 18). This is a readiness-to-publish decision problem, not a content generation problem. Train ContentReadinessClassifier + ExecutionGapDetector.
- **14B models don't fit Node Echo** — Qwen 2.5 14B (deal-quality-scoring, lead-quality-scoring) requires K11 Alpha RX 780M (16GB). Don't schedule 14B on Node Echo 12GB.

## Output Template

Each scan appends a new section to `QLORA_TRAINING_PLAN.md`:

```markdown
## 🚀 Ecosystem Scan — [DATE RANGE] (Cron Audit)

### New Training Data Sources (since [LAST DATE])
[Table: Source | Volume | Delta | Signal Type]

### 🆕 NEW Adapter Ideas ([DATE RANGE])
[Table: Adapter | Problem | Training Data | Impact | Hardware]

### Key Patterns ([DATE RANGE])
[Numbered list of 5-10 patterns]

### Updated Recommendation ([DATE])
[Numbered priority list with priority labels: CRITICAL/HIGH/MEDIUM/LOW and hardware]
```

## Session Close Checklist

- [ ] QLORA_TRAINING_PLAN.md updated with new section
- [ ] **qlora_training_plans status checked — training actually STARTED (not just planned)**
- [ ] Daily memory file written with findings
- [ ] Agent dreams updated
- [ ] Knowledge bridge broadcast to all agents
- [ ] Second brain entry written (expires_at = NOW() + 30 days)
- [ ] Flag items needing Brian's decision (e.g. hardware procurement)
