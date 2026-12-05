---
name: model-fine-tuning
description: End-to-end fine-tuning pipeline — extract training data from Hermes session DBs, explore AnythingLLM knowledge bases for synthetic Q&A generation, store curated conversations in PostgreSQL, run QLoRA fine-tuning on Gemma/Llama/Qwen models, evaluate and deploy fine-tuned adapters via llama.cpp.
version: 1.1.0
platforms: [linux]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Model Fine-Tuning

Class-level skill for fine-tuning a model (especially Gemma 4 12B) to act as an infrastructure agent with Hermes tool-use patterns. Covers data extraction, curation, synthetic generation, QLoRA training, evaluation, and deployment.

## Triggers

- User wants a local model to replace an API-based agent
- User has a Hermes session history they want to distill into training data
- AnythingLLM workspace contains knowledge docs useful for synthetic Q&A generation
- User wants to teach a model the agent's specific tone, tool-use format, and domain knowledge
- **User wants a scraping extraction adapter for Penny (Qwen 2.5 7B Q6)** — QLoRA fine-tuning for web scraping: extract names, businesses, classify person vs. business from web pages

### Multiple Specialized Adapters Architecture (see `penny-morpheus-pipeline` skill)
Penny runs **multiple QLoRA adapters**, each specialized for a specific task. The base model stays the same; only the LoRA weights change. Switch adapters at inference time depending on the task. See the `penny-morpheus-pipeline` skill for the full adapter architecture including Morpheus (Qwen 2.5 14B Q6), Gemma4 (Gemma 4 12B Q8), and Qwen 3.6-35B-A3B (EVO-X1 / CPU mini PC).

### Multiple Specialized Adapters Architecture
Penny will run **multiple QLoRA adapters**, each specialized for a specific task. The base model (Qwen 2.5 7B Q6) stays the same; only the LoRA weights change. Switch adapters at inference time depending on the task. Multiple adapters can run simultaneously if VRAM allows (~8-9GB total for two adapters).

| Adapter | Task | Training Data | Priority |
|---------|------|---------------|----------|
| Penny-Scraper | Extract names/businesses from web pages | Web scrape data (nashville, chicago, etc.) + **migration_oliabo (94K)** | 1 (primary) |
| Penny-Social | Extract handles/connections from profiles | `social_extraction_train.json` (adapted) | 2 |
| Penny-Scoring | Score leads for pipeline placement | `lead_scoring_train.json` (adapted) | 3 |
| Penny-Hotspot | Geographic lead concentration analysis | `hotspot_analysis_train.json` + **Oliabo Edina event data** | 4 |
| Penny-Intelligence | Deep discovery / accidental intelligence | To be defined | 5 |
| **Penny-ObituaryExtractor** | **Extract structured records from obituaries** | **`lead_scraper.obituary_raw` (129,541 rows)** | **HIGH** |
| **Penny-BlockReason** | **Predict enrichment task failure before queueing** | **`people.tasks_junk_purge_20260827` (13,440 rows)** | **HIGH** |
| **Penny-OrgEnrich / Morpheus-OwnerFinder** | **Emit org-enrichment plan & find decision-makers** | **`people.organizations` (29K) + `people.org_tasks` (127K)** | **HIGH** |
| **Penny-EmailSendRouter** | **Predict deliverability, rank, and optimal send schedule** | **`people.email_tracking` (547K) + `conversations` (3K) + `email_social_tracker` (11K)** | **HIGHEST** |
| **Morpheus-ContactFusion / Penny-ContactMerge** | **Fuse phone & email fragments into contactable records** | **`people.phones` (20M) + `people.emails` (7.6M) + mappings** | **HIGHEST** |

### Critical Bottleneck: Contact Fragmentation
The #1 revenue bottleneck in the ecosystem is contact fragmentation: enrichment has abundant phone numbers AND email addresses, but they are not joined to the same person. As of Aug 27, 2026:
- `people.phones`: 20,035,176 phone numbers
- `people.emails`: 7,624,474 email addresses  
- But only **1 person has both phone and email** in the database
- ~95K dial-able phone numbers sit unused in the DB due to missing email matches
- This prevents outbound calls despite abundant contact data

**Impact:** Training Morpheus-ContactFusion/Penny-ContactMerge to fuse phone↔email↔name↔location fragments converts ~95K un-contacted, dial-able numbers into an immediate outbound queue, directly addressing the 15-day $0-revenue streak from GotBackup.

### Existing Adapter Configs
| **Penny-ObituaryExtractor** | **Extract structured records from obituaries** | **`lead_scraper.obituary_raw` (129,541 rows)** | **HIGH** |
| **Penny-BlockReason** | **Predict enrichment task failure before queueing** | **`people.tasks_junk_purge_20260827` (13,440 rows)** | **HIGH** |
| **Penny-OrgEnrich / Morpheus-OwnerFinder** | **Emit org-enrichment plan & find decision-makers** | **`people.organizations` (29K) + `people.org_tasks` (127K)** | **HIGH** |
| **Penny-EmailSendRouter** | **Predict deliverability, rank, and optimal send schedule** | **`people.email_tracking` (547K) + `conversations` (3K) + `email_social_tracker` (11K)** | **HIGHEST** |
| **Morpheus-ContactFusion / Penny-ContactMerge** | **Fuse phone & email fragments into contactable records** | **`people.phones` (20M) + `people.emails` (7.6M) + mappings** | **HIGHEST** |

### Existing Training Data Inventory
Before creating new training data, audit what already exists:

| File/Table | Examples/Rows | Relevance |
|------------|---------------|-----------|
| `training_datasets/social_extraction_train.json` | 2001 | Social handle extraction (gemma4:e4b format, needs adaptation) |
| `training_datasets/social_extraction_val.json` | 501 | Validation split |
| `training_datasets/lead_scoring_train.json` | 4001 | Lead scoring (gemma4:e4b format, needs adaptation) |
| `training_datasets/lead_scoring_val.json` | 1001 | Validation split |
| `training_datasets/hotspot_analysis_train.json` | 11 | Geographic analysis |
| `training_datasets/hotspot_analysis_val.json` | 6 | Validation split |
| `training_datasets/QLORA_ADAPTERS.md` | — | Existing adapter configs for gemma4:e4b |
| `nashville_website_scrapes.json` | ~50 URLs | Raw scraped website content |
| `chicago_scraped_leads.json` | Unknown | Scraped lead data |
| `training_data/instagram_leads.jsonl` | 3 | Instagram lead data |
| **`people.migration_oliabo`** | **94,477 records** | **Real lead names, businesses, orgs** |
| **`lead_scraper.obituary_raw`** | **129,541 rows** | **99.9% unprocessed obituaries** |
| **`lead_scraper.top_earners`** | **71 rows** | **Businessforhome.org lifetime top earners** |
| **`lead_scraper.source_reputation`** | **11 rows** | **Tiers with bounce_rate, avg_quality_score** |
| **`people.organizations`** | **29,334 rows** | **Organizations for org-level lead gen** |
| **`people.org_tasks`** | **127,557 rows** | **Org tasks (owner_search, tx_gov_enrich, etc.)** |
| **`people.tasks_junk_purge_20260827`** | **13,44000+ rows** | **Auto-labeled junk (bad_name/business name)** |
| **`people.fleet_knowledge`** | **2,253 rows** | **Agent status/finding messages** |
| **`people.email_tracking`** | **547,880 rows** | **Sent emails with engagement signals** |
| **`people.conversations`** | **3,047 rows** | **Email conversations** |
| **`people.email_social_tracker`** | **11,145 rows** | **Email social engagement** |
| **`people.invitation_tracking`** | **2,090 rows** | **Invitation tracking** |
| **`ecosystem_central.money_flow`** | **112 rows** | **Revenue-tracking API** |
| **`ecosystem_central.money_flow_snapshots`** | **328 rows** | **Revenue snapshots** |
| Instagram pipeline data | final_training.jsonl (16,003 lines), etc. | Instagram lead training data |

### Existing Adapter Configs
`/home/successbrian/training_datasets/QLORA_ADAPTERS.md` contains 4 adapters for gemma4:e4b (social_extraction, lead_scoring-realtor, lead_scoring-health, hotspot_analysis). These can be repurposed as templates for Qwen 2.5 7B Q6 adapters — same LoRA structure, different base model.

### Hardware Limitations for Specific Platforms (Added 2026-08-26)
Certain hardware platforms have architectural limitations that make them unsuitable for continuous online training/fine-tuning, even if they can run inference effectively. These platforms should be used as pure inference engines with model updates performed externally.

**Aoostar MACO Nodes (Ryzen 7 6850H + Radeon 680M iGPU):**
- **UMA Capacity Collisions:** 24GB physical LPDDR5X capped at 16GB UMA for iGPU → inference (9GB) + fine-tuning overhead (10-12GB) = OOM/DeviceLost
- **Memory Bus Saturation:** LPDDR5X-6400 (102.4 GB/s max) → backpropagation doubles memory traffic → inference token generation → near zero
- **ROCm/gfx1031 Fragility:** Radeon 680M (gfx1031, RDNA2) lacks native upstream Tier-1 support in PyTorch ROCm → unstable training loops with bitsandbytes/QLoRA
- **Thermal & Power Throttling:** Combined CPU (prompt ingestion) + iGPU (matrix operations) load hits 65-70W thermal wall → sustained training induces package throttling to base clocks (3.2GHz CPU / <1.5GHz GPU)

**Verdict:** These nodes must remain **pure inference engines**. Model adaptation must be performed asynchronously off-node or via deterministic schema guidance (GBNF grammars, prompt caching, external distillation).

See the Gemini Pro research in session 2026-08-26 for full details on why continuous online training fails on this hardware and the recommended off-node training pipeline.

### Hardware Limitations for Specific Platforms (Added 2026-08-26)
Certain hardware platforms have architectural limitations that make them unsuitable for continuous online training/fine-tuning, even if they can run inference effectively. These platforms should be used as pure inference engines with model updates performed externally.

**Aoostar MACO Nodes (Ryzen 7 6850H + Radeon 680M iGPU):**
- **UMA Capacity Collisions:** 24GB physical LPDDR5X capped at 16GB UMA for iGPU → inference (9GB) + fine-tuning overhead (10-12GB) = OOM/DeviceLost
- **Memory Bus Saturation:** LPDDR5X-6400 (102.4 GB/s max) → backpropagation doubles memory traffic → inference token generation → near zero
- **ROCm/gfx1031 Fragility:** Radeon 680M (gfx1031, RDNA2) lacks native upstream Tier-1 support in PyTorch ROCm → unstable training loops with bitsandbytes/QLoRA
- **Thermal & Power Throttling:** Combined CPU (prompt ingestion) + iGPU (matrix operations) load hits 65-70W thermal wall → sustained training induces package throttling to base clocks (3.2GHz CPU / <1.5GHz GPU)

**Verdict:** These nodes must remain **pure inference engines**. Model adaptation must be performed asynchronously off-node or via deterministic schema guidance (GBNF grammars, prompt caching, external distillation).

See the Gemini Pro research in session 2026-08-26 for full details on why continuous online training fails on this hardware and the recommended off-node training pipeline.

### Training Data Requirements
- **Format:** Input (raw webpage text/HTML) → Output (structured JSON: `{"person": "...", "business": "...", "role": "..."}`)
- **Volume:** 500-2000 labeled examples minimum
- **Sources:** Existing scraped data (Nashville, Chicago, Instagram), social_extraction_val.json, hotspot_analysis_val.json
- **Augmentation:** Non-English names, typos, abbreviations, ambiguous cases (person vs. business)

### Training Configuration
- **Method:** QLoRA via Unsloth + PEFT
- **Base model:** Qwen 2.5 7B Q6
- **LoRA rank:** 16 or 32
- **LoRA alpha:** 16 or 32
- **Dropout:** 0.05-0.1
- **Learning rate:** 1e-4 to 2e-4
- **Batch size:** 4-8
- **Gradient accumulation:** 2-4
- **Epochs:** 3-5
- **Precision:** BF16 or FP16 for LoRA weights

### Acceptance Criteria
- Name extraction accuracy >85%
- Business extraction accuracy >85%
- Classification (person vs. business) >80%
- Training completes on RTX 3060 12GB without OOM
- Adapter integrates into existing Penny batch pipeline (prompt/clear/prompt/clear)

### Integration
- Adapter loads at inference time alongside base Penny model
- Output format: structured JSON with person, business, role, confidence
- Stage 2 (intelligence discovery) receives adapter output for deeper analysis

## Step 1 — Create the Training Database

```sql
CREATE DATABASE llm_trainer;

-- Schema for agent-specific training data
CREATE SCHEMA IF NOT EXISTS altair;

-- Track fine-tuning experiments
CREATE TABLE IF NOT EXISTS altair.training_runs (
  id SERIAL PRIMARY KEY,
  model_base TEXT NOT NULL,
  method TEXT DEFAULT 'qlora',
  hyperparams JSONB,
  example_count INTEGER,
  metrics JSONB,
  adapter_path TEXT,
  notes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Step 2 — Extract Training Data from Multiple Sources

## Step 3 — Mine AnythingLLM for Knowledge Documents

## Step 4 — QLoRA Fine-Tuning (When GPU Available)

### Training Status Verification

**Database:** Training uses `llm_trainer` database with `altair` schema (not `leads_db` which is for lead data).

**Query PostgreSQL for current step, loss, and elapsed time:**

```bash
sudo -u postgres psql -d llm_trainer -At -c "SELECT id, metrics FROM altair.training_runs WHERE metrics->>'status' = 'running' ORDER BY id DESC LIMIT 1;"
```

**Check filesystem checkpoints (primary location):**

```bash
ls -d ~/.hermes/profiles/<profile>/models/<model-version>/checkpoint-* | wc -l
```

**Note:** Database progress (via `on_step_end` callback) updates every step; filesystem checkpoints save every 15 steps. DB step may be ahead of latest checkpoint directory.

**Check secondary checkpoint locations (resilient training):**

Some training scripts use `/home/llm-training/models/<model-version>/` to avoid profile-specific path issues or for CPU-resilient training that skips DB callbacks:

```bash
ls -d /home/llm-training/models/altair-brain-resilient/checkpoint-* 2>/dev/null | sort -V
```

**Verify no active training process:**

```bash
# Check for any training processes
ps aux | grep -E "train.*altair|train.*brain|resilient_train" | grep -v grep

# Check specific log file mtimes to detect hung processes
ls -lat /home/llm-training/logs/cpu_train_*.log 2>/dev/null | head -5
```

When logs show training stuck at low step counts (e.g., step 590-598) with no checkpoint creation, the process likely crashed or stalled.

See `references/completion-verification.md` for the first full CPU training completion (Jul 12, 2026) with measurements, verification commands, and loss trajectory.
See `references/training-status-check.md` for the full verification procedure.

See `references/resilient-training-state-verification.md` for the two-state problem when using resilient_train.py — training_state.json may show progress ahead of saved checkpoints.

See `references/gpu-cpu-mismatch-detection.md` when training shows high CPU but no progress in checkpoints.

See `references/training-state-stale-detection.md` when `training_state.json` timestamp is significantly older than the training log — common with `--no_log_to_db` scripts that don't update the state file.

### VRAM Stall Detection (Critical: 86% VRAM Hang - Jul 9, 2026)

When VRAM reaches **86%** on Radeon 780M, training hangs at 0% progress with no forward movement. This indicates VRAM fragmentation or optimizer allocation failure. See `references/vram-stall-detection.md` for detection and mitigation.

### ROCm VRAM Monitoring (Pattern: Jul 9, 2026)

When ROCm appears unstable, VRAM monitoring distinguishes real GPU usage from cached memory:

```bash
# VRAM spike indicates model loaded on GPU
rocm-smi --showmeminfo vram    # Expected: 24-30 GB during GPU training

# Cached VRAM (no active training)
rocm-smi --showmeminfo vram    # Stuck at 3.4-3.7 GB

# Check active GPU processes
rocm-smi --showpids            # "No KFD PIDs" = cached VRAM
ls -la /proc/<pid>/fd/ | grep -E "kfd|renderD128"  # Active GPU FDs
```

**Key insight:** VRAM spiked to 30GB on Jul 9, proving 780M GPU loads the model successfully. Processes crashed within minutes of loading complete — indicating compute-time instability, not model-load failure.

### CPU Training (Proven Path — K11-Alpha, Jun 2026)

K11-Alpha has PyTorch 2.12.0+rocm7.2, ROCm detects the Radeon 780M GPU but **crashy on actual compute** (SIGSEGV). CPU training is the proven, crash-proof path.

## Step 5 — Evaluation

## Step 6 — Deployment

### Merged: CPU Training Performance (from cpu-training-performance)

Measured on K11-Alpha (Ryzen 9 8945HS, 96GB DDR5) for Gemma 4 12B LoRA r=16:

| max_length | Tokens | Step time | 1-epoch ETA |
|------------|--------|-----------|-------------|
| 128 | 356K | ~1.8 min | ~22 hours |
| 256 | 695K | ~5 min | ~58 hours |
| 512 | 1.3M | ~5.6 min | ~60 hours |
| 1536 | 2.7M | ~4 min (after warmup) | ~180 hours |
| 2048 | 3.3M | ~11 min | ~180 hours |

**Key insight:** max_length=128 gives best speed. Training speed can accelerate mid-run (warm-up period). Late-stage slowdown plateaus at ~25-35 min/step — it does NOT escalate infinitely.

**Thermal throttling:** Ryzen 8945HS at 93.4°C throttles significantly. Killing competing processes (enrichers, scrapers) drops load from 36→12-15.

**First confirmed full CPU completion** (Jul 12, 2026): 709/709 steps, 55.5 hours, final loss 0.0763.

See `references/cpu-training-performance.md` for full measurements, thermal throttling patterns, ROCm iGPU reality check, training completion verification, and ROCm SIGSEGV workarounds.
See `references/train_altair_brain-retirement-postmortem-jul12.md` for the complete retirement post-mortem (Jul 12, 2026) covering Phase 1/2 results, artifacts preserved, lessons learned, and future training triggers.

### Merged: Training Resilience & Recovery (from llm-training-resilience + gemma-training-recovery)

**Design for survival:** A robust training system that survives PostgreSQL outages, system crashes, and auto-resumes from checkpoints.

**Recovery scenarios:**
| Scenario | Recovery |
|----------|----------|
| PostgreSQL down | Training continues, logs to local_events.jsonl, syncs when DB recovers |
| Process SIGKILL | Next start finds latest checkpoint and resumes |
| System reboot | Systemd auto-restarts service, resumes from checkpoint |
| Out of memory | Graceful shutdown with 300s timeout, checkpoint preserved |

**DB Callback Resilience:** All `db_log_*` functions check for `None` connection and return silently on failure. `--no_log_to_db` flag skips all DB writes for maximum stability.

**Checkpoint resume pattern:** PEFT-only checkpoints (adapter_model.safetensors + adapter_config.json) need manual state restoration:
```python
trainer.create_optimizer()
trainer.create_scheduler(...)
trainer.optimizer.load_state_dict(torch.load(str(checkpoint / "optimizer.pt")))
trainer.state.global_step = checkpoint_step
trainer.train()
```

**Stall detection key signals:**
| Signal | Healthy | STOPPED |
|--------|---------|---------|
| Process state | R (running) | T (stopped) — send `kill -CONT` |
| CPU | >200% | Near 0% |
| Log step updates | Recent | Stale hours |

**Post-completion verification:** Check `trainer_state.json` has `global_step == max_steps` AND `should_training_stop: true`. Filesystem artifacts are ground truth — DB may lag.

See `references/training-resilience.md` for full setup (systemd unit, wrapper scripts, health checks, PEFT inference_mode pitfalls, CPU/GPU performance baselines, and the multi-brain training strategy).

See `references/gemma-training-recovery.md` for checkpoint resume, PostgreSQL crash fixes, state staleness detection, and the offline `trainer_state.json` vs log step verification pattern.

### Merged: Training Question Generation (from r1-training-question-generation)

When the training dataset needs expansion with domain-specific questions, generate targeted questions by:
1. Read existing questions file first (avoid duplicates)
2. Analyze system state: lead pipeline (PostgreSQL), agent conversations (Hermes session DB), knowledge store (AnythingLLM), infrastructure, business metrics
3. Rotate topic areas each batch
4. Be specific — reference observed data with concrete numbers
5. Ask WHY — not just "what is this" but "what should happen"
6. Each batch: exactly 25 questions, sequential numbering

See `references/training-question-generation.md` for format template, pitfalls (duplicate generation, file staleness, count consistency), and the pipeline-disconnects reference data.

## Ecosystem Training Data Audit

When the QLoRA training plan needs updating with new adapter opportunities, run a systematic ecosystem scan to discover untapped training signals in PostgreSQL.

### Triggers
- User asks to "review the ecosystem for training ideas"
- QLoRA training plan is stale (>24h since last scan)
- New tables/columns appear in `ecosystem_central`, `people_unified`, or `intel_hub_prod`
- Adapter queue is empty but hardware is idle

### Scan Procedure

**1. Read the current plan first**
```bash
read_file /home/successbrian/QLORA_TRAINING_PLAN.md
```
Note the last scan date and existing adapter list to avoid duplicates.

**2. Scan for new/changed files since last plan update**
```bash
find /home/successbrian -maxdepth 3 -type f -newer /home/successbrian/QLORA_TRAINING_PLAN.md \( -name "*.py" -o -name "*.md" -o -name "*.json" -o -name "*.yaml" -o -name "*.yml" \) 2>/dev/null | grep -v -E '(node_modules|.git|__pycache__|.hermes|\.a2a|agents/workspace|.ollama)'
```

**3. Query ecosystem_central for table inventory**
Focus on:
- New tables (`information_schema.tables` filtered by `pg_total_relation_size > 10KB`)
- Row counts via `pg_class.reltuples` (fast estimate)
- Schemas: `public`, `lead_scraper`, `pipeline`, `enrichment`, `successbrian_os`, `altair`

**4. Identify training signals in new tables**
Look for:
- **Labeled classification**: `status`, `category`, `type`, `label` columns with low cardinality
- **Regression targets**: `score`, `rating`, `price`, `value` columns
- **Structured extraction**: `specs JSONB`, `ai_summary`, `entities JSONB`
- **Sequential labels**: `pass1`/`pass2`/`pass3` actions, state transitions
- **Quality signals**: `confidence`, `relevance_score`, `engagement_score`

**5. Cross-reference with hardware constraints**
- **Node Echo RTX 3060 (12GB)**: small adapters, small datasets (<50K rows), simple tasks
- **K11 Alpha RX 780M (16GB)**: medium adapters, medium datasets (50K-200K rows), complex tasks
- **Do NOT train on**: Aoostar MACO nodes (UMA/ROCm limitations), CPU-only unless forced

**6. Propose adapters with this schema**
| Adapter | Problem | Training Data | Impact | Hardware |
|---------|---------|---------------|--------|----------|
| Name | What it predicts | Table + columns + row count | Revenue/effort impact | Target node |

**7. Update `/home/successbrian/QLORA_TRAINING_PLAN.md`**
Append a new dated section with:
- New data sources discovered (table, volume, signal type)
- New adapter proposals ranked by impact
- Key patterns observed in the data
- Updated hardware assignment

### Key Patterns to Watch For
- **Unlabeled prediction gaps**: AI predicts one field (category/specs) but not the next (deal_score/quality)
- **Fully labeled pipelines**: Tables with 5-class status transitions or 1-10 quality scores
- **JSONB enrichment**: `ai_summary`, `entities`, `specs` fields that contain structured AI output
- **Compound growth**: Tables doubling week-over-week (tasks, social_profiles, entity_harvest)
- **Synthetic data flags**: Always check `notes` or schema comments for "synthetic" — do NOT train on per Brian's standing rule

### Pitfalls
- **Validate hardware before scheduling training (Sep 7 2026).** `QLORA_TRAINING_PLAN.md` assigned Penny adapters to Node Echo RTX 3060 and Morpheus adapters to K11 Alpha RX 780M, but Node Echo is unreachable via SSH and K11 Alpha has an old Radeon HD 6470M with no ROCm compute. 0 adapters trained. **Pre-flight check:** `ssh -o ConnectTimeout=5 <host> 'nvidia-smi || rocm-smi --showid || echo no-gpu'` must confirm the GPU exists and is compute-capable before scheduling. See `references/qlora-hardware-validation-sep7-2026.md` for the full audit.
- `pg_stat_user_tables.n_tup_ins` shows cumulative inserts, not current row count — use `pg_class.reltuples` for estimates
- `information_schema.columns` may not exist on remote nodes — query local ecosystem_central only
- Some schemas (`pipeline`, `enrichment`, `altair`) require explicit qualification
- `free_model_offers` is actively updated — treat as live intelligence, not static corpus
- `extracted_items` has `ai_summary` JSON but **0 deal_scores** — this is the highest-value training gap

### Reference
See `references/qlora-training-plan-audit-sep7-2026.md` for the Sep 7 scan that discovered 9 new adapter ideas from ecosystem_central tables.

## References
See `references/penny-qlora-training-plan.md` for the QLoRA training plan for Penny (Qwen 2.5 7B Q6) scraping adapter on RTX 3060 12GB.

See `references/training-data-from-databases.md` — Extract real training examples from people_unified, lead_scraper, bios, and scrape_contents tables
- **references/training-status-check.md** — Query patterns for checking training progress via PostgreSQL and filesystem
- **references/no-log-to-db-monitoring.md** — Monitoring when `--no_log_to_db` is active; trust checkpoint trainer_state.json not log percentages; stale alert detection
- **references/trainer-state-mtime-discrepancy-jul10.md** — trainer_state.json mtime lags behind log progress when step time degrades; distinguish lagging saves from stuck training
- **references/cpu-training-progress-extraction.md** — Extract progress from log files when `--no_log_to_db`; handle log/trainer_state.json discrepancy (log ahead of checkpoint)
- **references/resilient-training-state-verification.md** — Two-state problem (training_state.json vs checkpoints) for resilient training scripts; checkpoint save race conditions
- **references/script-path-distinction.md** — Distinguish between resilient_train.py and train_altair_brain.py --no_log_to_db states; identify which script is actually running by checking process command line
- **references/cpu-training-late-stage-slowdown.md** — Late-stage step time degradation pattern (130x slowdown observed at 84% completion on Gemma 4 12B CPU)
- **references/path-typo-checkpoint-resume.md** — Path typo detection for checkpoint resume failures (altatair vs altair)
- **references/cpu-training-late-stage-slowdown.md** — Late-stage step time degradation pattern (130x slowdown observed at 84% completion on Gemma 4 12B CPU)
- **references/training-progress-discrepancy-jul08.md** — Cross-check DB, filesystem, and process timestamps to detect hung training
- **references/rocm-vram-monitoring.md** — VRAM spike monitoring to verify GPU actually used (vs cached); differentiate cached VRAM from active GPU training
- **references/librarian-alert-race-condition.md** — False negative detection when alerts race process start; cross-check timestamps when `--no_log_to_db`
- **references/false-negative-monitoring-bug-jul11.md** — Pattern matching bug where librarian_check.py monitors `resilient_train` but actual script is `train_altair_brain.py`
- **references/vram-stall-detection.md** — VRAM stall pattern detection (86% VRAM hang); differentiate hung GPU from working training
- **references/vram-stall-detection.md** — VRAM stall pattern detection (86% VRAM hang); differentiate hung GPU from working training
- **references/gpu-cpu-mismatch-detection.md** — GPU-specific monitoring when --no_log_to_db; differentiate fresh runs from hung processes
See `references/training-state-stale-detection.md` — training_state.json stale/unrelated when --no_log_to_db flag is active; detect via process command line + log mtime
See `references/train_altair_brain-retirement-postmortem-jul12.md` — train_altair_brain.py retirement post-mortem (Jul 12, 2026): Phase 1/2 results, 80 CPU/17GB RAM freed, artifacts preserved, future triggers

See `references/architecture-deliberation-task7-jul2026.md` — Architecture deliberation Task 7 (Jul 18, 2026): Qwen 3 / Gemma 5 / Llama 4 base model selection; 4-bit vs 8-bit vs fp16 quantization; LoRA r=16 vs r=32 vs full fine-tune. Decision: Qwen 3 14B + 4-bit QLoRA + r=16 as primary; defer 32B/70B, 8-bit, fp16, full fine-tune until GPU node procured (Task 2).

## Status
- Research started: 8am today
- DealsDesk handles compute procurement
- Altair + Brian orchestrate and execute
- **At least one adapter trained:** `penny:latest` exists in Ollama (6.5GB vs base 4.7GB) - +1.8GB delta confirms LoRA adapter applied ~Aug 8. Likely Penny-Scraper trained on migration_oliabo or scraped JSON data.
- **Email engine live:** `pipeline/email-scheduler.py` sending emails with engagement tracking (99 sent on Aug 28 before rate limit)
- **Engagement ground truth compounding:** email_tracking, conversations, email_social_tracker, invitation_tracking growing daily
- **Critical bottleneck identified:** Contact fragmentation (95K phones + 31K emails, only 1 person has both) - Morpheus-ContactFusion is highest priority

## Scripts
- **scripts/verify_training_checkpoint.sh** — Check training checkpoint paths before restart; detect typos
- **scripts/check_training_progress.sh** — Monitor Altair training progress; extract log vs checkpoint discrepancies for cron monitoring

## Templates
- **templates/train_qwen36_27b_gpu.py** — Qwen 3.6 27B LoRA for 780M iGPU (Bravo, ~62 GB bf16, 1-3 days)
- **templates/train_qwen25_7b_cpu.py** — Qwen 2.5 7B LoRA for CPU (Gamma 64c, ~19 GB, 4-8 hrs/epoch)
- **templates/quick-start-cpu-training.py** — Generic CPU training starter