# Checkpoint-585 Discovery (Jul 9, 2026)

When PostgreSQL shows step 598 but no checkpoint-598 exists:

```sql
SELECT id, metrics->>'step', metrics->>'status' 
FROM altair.training_runs 
WHERE id = 46;
```

Result: `step: 598, status: failed_crashed`

But checkpoint search found only checkpoint-585 as highest:
```bash
ls /home/successbrian/.hermes/profiles/altair/models/altair-brain-v1/
# Shows: checkpoint-570, checkpoint-585
```

## Why the discrepancy?

1. Trainer saves checkpoints at `save_steps=500` intervals in original config
2. No checkpoint was saved during the final steps (585-598) before crash
3. DB callback was updating `global_step` in real-time during training
4. On crash, the in-memory state was lost, but DB retained the last update

## Resolution

- Use checkpoint-585 (global_step: 585, epoch: 0.8257) as resume point
- 124 steps remaining (586-709)
- Training resumed successfully but stalled on AMD 780M iGPU due to VRAM exhaustion

## AMD 780M VRAM Issue

- Gemma 4-12B needs ~48GB VRAM minimum
- AMD 780M iGPU has ~4GB actual VRAM (shared memory reported by PyTorch as 80GB via GTT)
- GPU usage dropped to 0% after 78 minutes while CPU stayed at 360%+
- Process had 167k+ context switches indicating memory thrashing
- libamdhip64.so GPF in dmesg confirms VRAM exhaustion crash

## Recommendation

- Wait for Bravo (96GB RAM) for better CPU training performance
- OR force pure CPU mode with `CUDA_VISIBLE_DEVICES=""` to avoid GPU thrashing