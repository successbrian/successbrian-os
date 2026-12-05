# Model Fleet Retirement Deliberation Pattern

## Context
When a training pipeline (e.g., `train_altair_brain`) is retired after producing LoRA adapters but **before** models are deployed to serving infrastructure, the deliberation must decide: **archive vs. serve**.

## Decision Framework

### Archive Triggers (ALL must be true for archive recommendation)
1. **Training pipeline retired** — No GPU training capacity exists; retraining blocked indefinitely
2. **Revenue pipeline operational WITHOUT model fleet** — Cash buyers found, grading engine live, price verification active, calculator built
3. **No revenue attribution instrumented** — Cannot attribute any deal to specific adapter specialization
4. **Hardware opportunity cost** — Models consume RAM/storage on inference nodes; base model + tooling suffices
5. **Future retraining path preserved** — Unsloth 4-bit QLoRA config archived for GPU-node retraining when velocity demands specialization

### Serve Triggers (ANY true blocks archive)
1. **Buy Score distribution proves adapter outperforms base** — Grade throughput metrics show > baseline
2. **Revenue velocity measured** — Deals/week baseline established, grade pass rate known, days-to-flip tracked
3. **Specialized adapter requested by cash buyer network** — Specific vertical/city demands fine-tuned behavior
4. **GPU training capacity restored** — EVO-X2/EPYC 9004 node online for iterative improvement

## Evidence Template for Archive Position

```json
{
  "position": "ARCHIVE ALL N MODELS — pipeline served purpose (proving X gap closures via Phase A/B), but revenue pipeline proved operational WITHOUT model fleet. [Specific wins] achieved in [time] with BASE model + tooling, not N LoRAs. No GPU training capacity exists. [Hardware freed] marginal. Revenue attribution pipeline NOT instrumented — cannot attribute any deal to specific adapter. Archive to cold storage, preserve training config for future GPU-node retraining ONLY when Buy Score velocity demands specialization.",
  "confidence": "XX%",
  "bottleneck": "Revenue velocity measurement NOT instrumented — [N] cash buyers UNGRADED, Buy Score distribution UNKNOWN, deals/week baseline MISSING. Cannot attribute revenue to model specialization until DealsDesk exposes grade throughput metrics.",
  "evidence": "1. [Postmortem/task ref]: '[Key quote showing revenue pipeline works without fleet]'\n2. '[Task status showing deliberation blocked]'\n3. '[Buy Score formula locked in production; DealsDesk price authority via API]'\n4. '[Hardware specs: inference capacity sufficient, NO training GPU capacity]'\n5. '[Remaining training skills exist but inactive]'\n6. '[Consensus: instrument existing pipeline for 2 weeks → measure velocity → scale infra to match grade throughput]'",
  "recommendation": "1. IMMEDIATE: Archive all N LoRA adapters (checkpoint-XXX, adapter_model.safetensors, adapter_config.json, tokenizer.json, training_args.bin) to ~/.hermes/profiles/altair/models/[pipeline-name]-v1/ — filesystem = ground truth per completion-verification.md.\n2. DO NOT serve any adapter via vLLM/llama.cpp until revenue attribution pipeline instruments Buy Score distribution per model.\n3. DEPLOY vLLM serving ONLY for BASE model (4-bit) on available GPUs for grading engine inference.\n4. INSTRUMENT 2-WEEK VELOCITY BASELINE: DealsDesk → export Buy Score distribution, deals/week, grade pass rate, days-to-flip, profit/deal.\n5. FUTURE TRAINING TRIGGER: Only when velocity metrics prove specialized adapter improves grade throughput > baseline.\n6. PRESERVE training skills + training config for GPU-node retraining when revenue demands it."
}
```

## Live Data References (Jul 2026 - train_altair_brain)

| Metric | Value | Source |
|--------|-------|--------|
| Models produced | 30 (Phase 1: 11, Phase 2: 8 blocks targeting 5 gaps) | task_005_postmortem |
| Training pipeline retired | Jul 12, 2026 | SOUL.md, task_005_postmortem |
| RAM freed | ~17GB on K11-Alpha DDR5 | SOUL.md |
| CPU load freed | ~80 | SOUL.md |
| GPU training capacity | NONE (4x RTX 3060 12GB inference-only) | SOUL.md, task_008 |
| Phase 2 wins | 11 cash buyers, deal_calculator.py, 25/25 NULL prices, legal foundation | task_008 |
| Buy Score formula | eBay Median Sold / Asking × Condition × Liquidity | task_008 |
| eBay Browse API | Production key ACTIVE | task_008 |
| Remaining training skills | model-fine-tuning, evaluating-llms-harness, llama-cpp, serving-llms-vllm, obliteratus | SOUL.md |

## Consensus Pattern (Observed Jul 18-19)

**All agents agree**: Measure velocity FIRST, scale infra SECOND.
- Altair: "Instrument existing pipeline for 2 weeks → measure velocity → scale infra to match grade throughput"
- DealsDesk: "Grade throughput → buyer absorption. Buy Score distribution UNKNOWN — critical gap"
- Meghan-Gamma: "Kill any infra spend that doesn't move deal velocity needle in 30 days"

## Filesystem Archive Location
```
~/.hermes/profiles/altair/models/altair-brain-v1/
├── checkpoint-709/ (or highest step)
│   ├── adapter_model.safetensors
│   ├── adapter_config.json
│   ├── tokenizer.json
│   └── training_args.bin
├── unsloth_config.yaml (QLoRA 4-bit config)
└── README.md (archive date, reason, retraining trigger)
```

## Verification Checklist for Next Deliberation
- [ ] Archive completed: all adapters moved to cold storage
- [ ] Base model serving deployed: vLLM on 4x RTX 3060 for grading engine
- [ ] Velocity baseline started: DealsDesk exporting Buy Score distribution
- [ ] Revenue attribution designed: source tag → grade → buyer match → revenue
- [ ] Future training trigger defined: grade throughput improvement threshold