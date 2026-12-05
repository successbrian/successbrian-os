# Task 6 Deliberation: 30-Model Fleet Decision (Jul 18, 2026)

## Outcome
**DECISION BLOCKED** — 30-model train_altair_brain fleet expansion deferred until Buy Score distribution measured.

## Context
- Phase 1: 11 LoRA adapters trained (Gemma 4 12B, LoRA r=16)
- Phase 2: 8 production blocks (10 hours overnight) targeting 5 gaps from Phase 1 analysis
- **Actual production output: 1 completed adapter** (altair-brain-v1, checkpoint-709, 709 steps, 55.5h, final loss 0.0763)
- Revenue pipeline operational WITHOUT model fleet: 11 cash buyers, deal_calculator.py, 25/25 NULL prices resolved, eBay Browse API production key ACTIVE

## Key Evidence
1. **altair-brain-v1 archived** at `~/.hermes/profiles/altair/models/altair-brain-v1/` with:
   - checkpoint-709 (final, step=709, should_training_stop=true)
   - adapter_model.safetensors (250MB LoRA weights)
   - adapter_config.json (LoRA r=16, alpha=32, dropout=0.05)
   - tokenizer.json, training_args.bin
2. **Task 8 consensus** (6 agents): Instrument pipeline 2 weeks → measure deals/week, grade pass rate, days-to-flip, profit/deal → THEN decide model fleet size
3. **Buy Score formula locked**: `eBay Median Sold / Asking Price × Condition × Liquidity` (deal_calculator.py)
4. **Critical gap**: Buy Score distribution UNKNOWN — DealsDesk cannot report % of pipeline clearing grade threshold
5. **11 cash buyers UNGRADED** — cash buyer absorption capacity unmeasured

## Decision Matrix
| Model | Status | Rationale |
|-------|--------|-----------|
| altair-brain-v1 (checkpoint-709) | **KEEP** | Single production adapter, serves via vLLM/llama.cpp on 4×RTX 3060 |
| Phase 1 intermediates (checkpoint-705) | **ARCHIVE** | Co-located, historical reference only |
| Remaining 28 planned adapters | **DEFER** | Only justify when grade pass rate demands specialization (vertical-specific deal grading, cash buyer matching) |

## Future Training Trigger
Only retrain when revenue pipeline hit rate (Buy Score > threshold %) demands specialized models:
- Vertical-specific deal grading (real estate, hardware, MLM, etc.)
- Cash buyer matching models
- Condition/liquidity assessment specialization

## Hardware Constraints
- **No GPU training capacity** on current hardware (K11-Alpha: 4×RTX 3060 12GB for inference only)
- DDR3 platform (E5-2650 v2) dead-end — 55.5hr/epoch too slow
- Preserve Unsloth 4-bit QLoRA config for future GPU-node (EVO-X2 or EPYC 9004)

## Revenue Attribution
Instrument DealsDesk → PostgreSQL (ecosystem_central.marketplace_listings) → Meghan-Assist-2 dashboard per Task 8 verification checklist before any fleet expansion.