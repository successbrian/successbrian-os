# Cloud GPU Alternative for ROCm Issues

## Problem

Gemma 4 12B training on ROCm/Radeon 780M crashes with SIGSEGV or gets stuck in data reload loops on CPU. On-premise hardware cannot complete the training.

## Observed Failure Modes (Jul 9, 2026)

| Issue | Symptom | Outcome |
|-------|---------|---------|
| GPU SIGSEGV | Model loads in ~5 min, crashes during step 0 | Training killed, no checkpoint |
| CPU data reload loop | 285GB+ read, <2MB write, stuck at "0/709" | Training never progresses |
| Memory pressure | Firefox bots consume 58GB swap, SIGKILL on processes | Processes die after 15-30 min |

## Solution

Use cloud GPU with NVIDIA CUDA for reliable training. Avoids both:
1. ROCm SIGSEGV crash patterns
2. Local memory pressure from Firefox scraper bots

## Providers

| Provider | GPU | Price/hr | Notes |
|----------|-----|----------|-------|
| RunPod | A100/H100 | $0.50-1.50 | Good for short jobs |
| Skyfall.ai | A10/A100 | $0.40-1.20 | Brian's preferred |
| Lambda Labs | A10/A100 | $0.50-1.00 | Reliable, fast |
| Vast.ai | Mixed | $0.30-1.00 | Cheap but variable quality |

## RunPod Quick Start

```bash
# SSH to instance
ssh ubuntu@<ip> -i ~/.ssh/runpod

# Install requirements  
pip install transformers peft datasets torch --upgrade

# Copy checkpoint and dataset
rsync -av ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-585 ubuntu@<ip>:/workspace/
rsync -av ~/.hermes/profiles/altair/models/altair-brain-v1/delegation_dataset.jsonl ubuntu@<ip>:/workspace/

# Run training
python train_altair_brain.py --gpu --no_log_to_db --resume_from /workspace/checkpoint-585

# Expected: 1-2 hours for 709 steps on A100
```

## Cost Estimate

- Remaining steps: 124 (checkpoint-585 → 709)
- A100: ~10-15 minutes for remaining steps
- Cost: $0.10-0.25 (very cheap to finish)

## Recommendation

When ROCm training fails 3+ times, **switch to Cloud GPU immediately**. The $1-2 cost is cheaper than hours of debugging.

## Reference

- Original checkpoint-585: `~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-585/`
- Dataset: `~/.hermes/profiles/altair/models/altair-brain-v1/delegation_dataset.jsonl`
- See `references/memory-pressure-mitigation.md` for Firefox bot kill scripts