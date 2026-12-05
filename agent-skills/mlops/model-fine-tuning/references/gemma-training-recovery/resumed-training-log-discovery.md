# Resumed Training Log Discovery Pattern (Jul 10, 2026)

When training Gemma 4 12B is resumed from a checkpoint via `python train_altair_brain.py --resume_from <path>`, the trainer writes to a timestamp-named log file in the checkpoint directory.

## Log File Naming

Resumed training creates logs with pattern:
```
train-resume-YYYYMMDD-HHMMSS.log
```

Example: `train-resume-20260710-060501.log`

These logs show:
1. Fresh tokenization phase (always runs on resume)
2. Model loading with PEFT adapter
3. Early training steps starting from resumed checkpoint

## Detection During Stealth Period

During CPU training's initial stealth period (10-30 min), the resumed log shows:
- Tokenization progress (0-100%)
- Model loading bars
- Training startup messages
- Then silence until first logging interval

## Verification Pattern

```bash
# Check for resumed training logs
ls -lt ~/.hermes/profiles/altair/models/altair-brain-v1/train-resume-*.log

# Check process status and correlate to log
PROCESS_PID=$(pgrep -f train_altair_brain)
stat ~/.hermes/profiles/altair/models/altair-brain-v1/train-resume-*.log | head -1

# If log mtime ≈ process elapsed time, training is progressing
ps -p $PROCESS_PID -o etime,cmd
```

## Correlation Indicators

| Log shows | Process status | Meaning |
|-----------|--------------|---------|
| 100% tokenize, Loading weights | 300%+ CPU | Training initializing, stealth period beginning |
| "STARTING TRAINING" messages | High RAM (25GB+) | Model loaded, ready to train |
| No new lines for 20+ min | CPU still 200%+ | Stealth period in progress |
| Step N/709 progression | Steady CPU | Normal training progress |

## Key Insight

The resumed training log (`train-resume-*.log`) and the standard training log (`train-cpu.log`, `cpu_train_v*.log` in `/home/llm-training/logs/`) are different files. Always check both locations for complete picture.