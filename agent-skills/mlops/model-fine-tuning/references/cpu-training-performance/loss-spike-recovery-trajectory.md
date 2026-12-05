# Loss Spike at Step 620 — Recovery Trajectory

## Observed Event (Jul 10-11, 2026)

During CPU training of Gemma 4 12B (LoRA r=16, 1 epoch, max_length=1536), a loss spike occurred at step 620 followed by full recovery within 13 steps.

## Trajectory

| Step | Loss | Grad Norm | LR | Notes |
|------|------|-----------|----|-------|
| 610 | 0.3533 | 1.387 | 1.013e-05 | Pre-spike baseline |
| 620 | **0.5989** | **4.116** | 8.248e-06 | **Spike peak** |
| 630 | 0.4315 | 2.179 | 6.554e-06 | Recovering |
| 640 | 0.3660 | 1.248 | 5.048e-06 | Fully recovered |
| 650 | 0.3745 | 2.096 | 3.735e-06 | Stable (normal variance) |
| ~653 | ~0.37 | — | — | Confirmed stable |

## Key Takeaway

Single-step loss spikes up to **0.6** in an otherwise well-behaved curve trending **0.4→0.35→0.37** are **not divergence**. Do not restart training or adjust learning rate based on one high loss value.

## Likely Cause

A hard training example batch — the spike came with an elevated grad_norm (4.116 vs typical 1.2-2.1), suggesting the optimizer hit a difficult example that temporarily disrupted the weight update direction. The AdamW optimizer's momentum and adaptive LR corrected within 10 steps.

## Verification Pattern When Spike Detected

```python
import json
with open("checkpoint-645/trainer_state.json") as f:
    state = json.load(f)

for entry in state['log_history'][-5:]:
    print(f"Step {entry['step']}: loss={entry['loss']:.4f}, grad_norm={entry.get('grad_norm', 'N/A')}")
```

If the next 2-3 logged loss values after the spike are trending back toward pre-spike levels, no intervention needed.
