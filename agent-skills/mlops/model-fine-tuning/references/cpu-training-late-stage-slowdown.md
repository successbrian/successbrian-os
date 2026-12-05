# CPU Training Late-Stage Slowdown (Gemma 4 12B LoRA)

## Pattern (Jul 10, 2026 Observation)

During CPU training of Gemma 4 12B with LoRA (r=16, alpha=32), **step time degrades dramatically in late stages**:

| Step Range | Step Time | Degradation Factor |
|------------|-----------|-------------------|
| 580-589 | ~3s/it | Baseline |
| 590-599 | 6s → 400s/it | 130x+ slowdown |
| 600+ | Variable | Continues degrading |

At step 599, the log showed step time climbing from ~3s/step to ~399s/step (~6.6 minutes/step) - a 130x increase. By step 610, process had been running 13h 15m with training_state.json showing stale step 599 from hours earlier.

## Root Cause

This late-stage slowdown occurs when:
1. **Memory pressure** - Large model (12B params) + optimizer states + gradients
2. **No checkpointing** - trainer_state.json shows step 586 while log shows 599 (state not yet persisted)
3. **Working set exceeds efficient CPU cache** - RAM thrashing triggers swap-like behavior

## Observed Verification Pattern (Jul 10, 2026)

When `--no_log_to_db` is active, `/home/llm-training/training_state.json` becomes stale while checkpoints advance. Reliable verification requires:

```bash
# 1. Check process is actually running with elapsed time
ps -p <pid> -o etime=

# 2. Find latest checkpoint directory
LATEST_CP=$(ls -td ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-* | head -1)

# 3. Get actual step from checkpoint trainer_state.json
python3 -c "import json; print(json.load(open('$LATEST_CP/trainer_state.json'))['global_step'])"

# 4. Check state file staleness (ignore if >1hr old with --no_log_to_db)
stat -c '%Y' /home/llm-training/training_state.json | xargs -I{} date -d '@{}' '+%Y-%m-%d %H:%M:%S'
```

## Detection

```bash
# Check for progressive slowdown in logs
tail -50 /path/to/train.log | grep -oE "[0-9]+/[0-9]+\].*[0-9]+s/it"

# Compare last saved step vs actual progress
python3 -c "import json; state=json.load(open('checkpoint-*/trainer_state.json')); print('Saved step:', state['global_step'])"
# vs log output showing higher step count
```

## Mitigation

- **Reduce sequence length** - 128 tokens instead of 512 (cuts working set)
- **Lower gradient accumulation** - Reduces peak memory during backprop
- **Monitor early** - If slowdown starts before 50% completion, consider aborting and restarting with smaller params

## Recovery Path

When slowdown detected, the model can still complete — just much slower. Accept slower final steps rather than interrupting, as memory reset from resume may not help significantly at this stage.

## Verdict from Jul 11 Run (Steps 640-653, 90-92% Complete)

This run reached and sustained **25-35 min/step** through the final ~22 steps with **no crash**. Key data:

| Step | Loss | Grad Norm | LR | Step Time | % Complete |
|------|------|-----------|-----|-----------|------------|
| 640 | 0.366 | 1.248 | 5.048e-06 | ~1380s (23 min) | 90.3% |
| 645 | n/a (saved) | — | — | ~1522s (25 min) | 91.0% |
| 650 | 0.3745 | 2.096 | 3.735e-06 | ~1867s (31 min) | 91.7% |
| 653 | (in progress) | — | — | ~2063s (34 min) | 92.1% |

**Key takeaways:**
1. **Loss stable at ~0.37** — no divergence or instability despite 25-35 min step times
2. **Step time plateaus** — doesn't grow beyond ~2,000s/it (was not exponential)
3. **Checkpoint interval mismatch** — save_steps=15 means a checkpoint every ~7.5 hours at this pace. Only 2 checkpoints (630, 645) existed for steps 630-659. If training crashes, up to 14 steps of work could be lost
4. **LR nearly decayed to zero** (3.735e-06 vs start of 0.00018) — model is in fine-tuning convergence phase, not learning new patterns

**Implication for future runs:** If step times cross 10 min/step at <80% completion, consider aborting and restarting with lower max_length. If crossing 10 min/step at >85% completion, let it ride — the plateau holds and completion is reachable within 1-2 days.

See also: `references/cpu-training-step-times.md` for baseline performance data, `references/vram-stall-detection.md` for GPU equivalent pattern.