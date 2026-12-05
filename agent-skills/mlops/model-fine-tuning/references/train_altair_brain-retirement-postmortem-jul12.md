# train_altair_brain.py Retirement Post-Mortem (Jul 12, 2026)

## Executive Summary
The 30-model Gemma 4 12B fine-tuning pipeline (Unsloth 4-bit QLoRA) was retired on **July 12, 2026** after completing its mission. Freed **~17GB RAM** on K11-Alpha (DDR5 platform). The "80 CPU cores" claim was inflated — actual relief was RAM on the DDR5 node; the DDR3 E5-2650 v2 platform was already a dead-end.

**Mission status: COMPLETE** — Phase 1 (11 models, 55.5 hrs) + Phase 2 (8 production blocks, 10hrs Jul 14-15) delivered measurable business artifacts. Revenue pipeline operates WITHOUT the 30-model fleet.

**Meghan Gamma (CEO) Deliberation (Jul 18, 2026):** Retirement was CORRECT. Marginal RAM relief on dead-end DDR3 platform; Phase 1/2 proved revenue pipeline works without 30-model fleet; preserve artifacts for future GPU-node training; trigger retraining only when revenue pipeline hit rate demands model specialization. Confidence: 92%.

---

## Pipeline Overview

| Phase | Scope | Duration | Key Output |
|-------|-------|----------|------------|
| Phase 1 | 11 base models | ~55.5 hrs (1 epoch) | First full CPU completion |
| Phase 2 | 8 production blocks | 10 hrs (Jul 14-15) | Targeted gap closure |

**Training script:** `~/.hermes/profiles/altair/scripts/train_altair_brain.py`
**Checkpoints:** `~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-709/`
**Method:** Unsloth 4-bit QLoRA, LoRA r=16, alpha=32

---

## Phase 2 Business Outcomes (Verified)

From Task 8 deliberation (Jul 18, 2026):

| Artifact | Status | Notes |
|----------|--------|-------|
| 11 cash buyers | ✅ Verified | Found in Phase 2 (10 hrs, 8 blocks) |
| `deal_calculator.py` | ✅ Built | Buy Score = eBay Median Sold / Asking × Condition × Liquidity |
| 25/25 NULL prices | ✅ Resolved | Price verification via eBay Browse API (production key live) |
| Legal foundation | ✅ Established | GA/FL tax liens mapped, 51 MN mobile home listings |
| 20+ marketplace sources | ✅ Active | Snipe alerts via Telegram + Redis |

**Critical gap identified:** Lead ingestion velocity — only Oliabo city agents feeding pipeline. Need parallel scraper fleet on K11-Alpha's 90+ crons for 10x intake.

---

## Technical Lessons Learned

### 1. CPU-Only Training is Viable but Slow
- **First full completion:** Jul 12, 2026 — 709/709 steps, 55.5 hrs, final agg loss 0.0763
- **Step time progression:** ~3s early → ~1,500s (25-30 min) late stage
- **Plateau, not escalation:** Late-stage slowdown plateaus at 25-30 min/step — does NOT continue exponentially
- **Survivable:** Training completes naturally at these speeds without OOM/crash

### 2. Process Contention is the Real Bottleneck
- **105 Python processes** = 8.9x slowdown vs isolated (Jun 20 ref)
- **Fix:** Kill competing enrichers/scrapers before training — drops load 36→12-15
- **`nice` is insufficient:** nice 10 still showed 494% CPU
- **Monitor:** `ps aux | wc -l` as health indicator

### 3. Checkpoint Resume Works — Path Must Be Exact
- **Failure mode:** Path typo (`altatair` vs `altair`) caused resume failure
- **Pattern:** PEFT-only checkpoints need manual optimizer/scheduler restoration
- **Verification:** `trainer_state.json` global_step == max_steps AND should_training_stop: true

### 4. DB Callback is Unreliable for Completion Detection
- PostgreSQL `altair.training_runs` may show `failed_crashed` even after successful completion
- **Ground truth:** Filesystem artifacts (checkpoint-709, adapter_model.safetensors timestamp)
- **Flag:** `--no_log_to_db` skips all DB writes for maximum stability

### 5. VRAM Exhaustion Forced CPU Path
- **Radeon 780M:** VRAM exhaustion at 24-30GB during GPU training (Jul 9)
- **ROCm SIGSEGV:** Compute-time instability, not model-load failure
- **Workaround documented:** `rocm-sigsegv-workaround-jul2026.md`

---

## Artifacts Preserved

| Artifact | Location | Size | Purpose |
|----------|----------|------|---------|
| `adapter_model.safetensors` | `checkpoint-709/` | 250MB | LoRA weights for inference |
| `adapter_config.json` | `checkpoint-709/` | <1KB | LoRA config (r=16, alpha=32) |
| `training_args.bin` | `altair-brain-v1/` | ~1KB | Serializable training config |
| `tokenizer.json` | `altair-brain-v1/` | ~2MB | Gemma 4 12B tokenizer |
| `README.md` | `altair-brain-v1/` | ~3KB | Training stats + usage instructions |
| 25+ reference docs | `cpu-training-performance/` | ~50KB | Institutional knowledge |

**Full loss trajectory** (by deciles): 2.07→1.13→0.84→0.60→0.50→0.39→0.076(agg)

---

## Future Training Triggers

**DO NOT RESUME on current hardware.** Triggers for restart:

| Trigger | Condition | Action |
|---------|-----------|--------|
| GPU node online | EVO-X2 delivered OR EPYC 9004 GPU node | Re-enable GPU training path |
| New base model | Gemma 5, Qwen 3, or equivalent 12B+ release | Fresh fine-tuning run |
| Deal flow velocity demand | Graded inventory > cash buyer capacity → need specialized model (grading, negotiation, legal) | Train task-specific adapter |
| CPU training efficiency | EVO-X2 $1499 proven vs more servers (Task 7 deliberation) | Evaluate CPU cluster economics |

**Meghan Gamma Decision Framework (Jul 18, 2026):**
- Current 11 cash buyers UNGRADED — measure velocity first (Task 8 consensus: instrument 2 weeks → measure deals/week → scale infra to match)
- Resolve Task 6 (30-model fleet decision) AFTER Buy Score distribution measured — archive non-revenue-critical models, keep only production-serving adapters
- Preserve `model-fine-tuning` skill + Unsloth 4-bit QLoRA config for future GPU-node training runs

---

## Skills Remaining Active

| Skill | Purpose |
|-------|---------|
| `model-fine-tuning` | Pipeline orchestration, data extraction, QLoRA |
| `evaluating-llms-harness` | MMLU, GSM8K, custom eval for fine-tuned models |
| `llama-cpp` | GGUF conversion, local inference deployment |
| `serving-llms-vllm` | High-throughput API serving when GPU available |
| `obliteratus` | Abliteration for refusal removal if needed |

---

## Cross-References

- `references/completion-verification.md` — Jul 12 completion verification commands
- `references/2026-06-19-training-results.md` — Early attempts, max_length=128 stability
- `references/2026-06-20-training-checkpoint-resume.md` — Checkpoint resume from step 30
- `references/2026-06-26-process-cleanup-impact.md` — Process cleanup dropped load 36→12
- `references/training-progress-check-jul2026.md` — Progress extraction from logs
- `references/rocm-sigsegv-workaround-jul2026.md` — GPU crash workaround
- `references/path-typo-checkpoint-resume.md` — Path typo lesson
- `deliberations/task_008_deliberation.md` — Phase 2 business outcomes verification
- `deliberations/task_005_postmortem_train_altair_brain.json` — Meghan Gamma deliberation output (Jul 18, 2026)
- `deliberation_task4_memory_inflation_hedge.md` — Retirement note line 36 (freed ~17GB RAM, DDR3 dead-end)