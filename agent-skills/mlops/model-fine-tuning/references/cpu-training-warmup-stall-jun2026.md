# CPU Training Step Times & Warmup Pitfall (Jun 19, 2026)

## Observed Behavior
Training #18-19 on K11-Alpha (Ryzen 9 8945HS, 8 cores/16 threads, 96GB RAM):
- warmup_steps=100 configured
- DB shows step progression but process was at step 1-7 for hours
- Process running at 500-580% CPU with 27GB RSS
- No checkpoints appearing despite save_steps=15

## Root Cause
The warmup_steps=100 setting causes the Trainer to log 100 warmup steps before any actual training steps begin. On CPU, each warmup step takes ~7-12 minutes. This means:
- 100 warmup steps = ~700-1200 minutes = 12-20 hours of warmup
- DB updates show warmup steps, but these aren't real training progress
- Checkpoints won't be saved until AFTER warmup completes

## Fix
Set warmup_steps=10 instead of 100:
```python
training_args = TrainingArguments(
    ...
    warmup_steps=10,  # Reduced from 100 - 70+ min was blocking real steps
    ...
)
```

## Verification Pattern
When training seems stalled:
1. Check `ps -p <pid> -o pid,pcpu,stat,etime` - is it using CPU?
2. Check DB: `SELECT metrics->>'step' as step FROM altair.training_runs WHERE id = X`
3. If step count is low (<10) but elapsed time is high (>1 hour), check warmup_steps
4. Verify directory modification time: `ls -la <output_dir>/` - if unchanged, no checkpoints

## Current Status (Jun 18, 11:00)
- Training #19 running 75+ minutes
- DB shows step 7, elapsed 1.4 hours
- Directory last modified Jun 17 (no checkpoints)
- Either still in warmup OR checkpoint write is broken
- Need to investigate further

## Resolution (Jun 19, 11:30)
- Updated train_altair_brain.py with `resume_from_checkpoint` pointing to checkpoint-30
- New run #20 loaded checkpoint successfully
- DB progress confirmed step 31 after 3-4 min warmup
- **Lesson:** warmup_steps=100 is fine if training is stable. The issue was checkpoint loss, not warmup itself.
- **Fix applied:** Added checkpoint resume to script, ensuring no progress loss on restart.