# CPU Training Monitoring (Jun 19, 2026)

## Process Status Verification

When training is running in background, always verify the actual process:
```bash
# Shows zombie wrapper (not useful)
ps aux | grep train_altair

# Shows actual Python process with elapsed time
ps -p <pid> -o pid,pcpu,stat,etime
# OR
ps aux | grep python3 | grep train_altair_brain
```

## DB vs Real Time Discrepancy

- DB elapsed shows callback timestamp, may lag behind actual process time
- Process etime shows true running duration
- Example: Process 17961 ran 3+ hours but DB showed 0.54 hours
- Always cross-check DB step count with process elapsed

## Checkpoint Verification

Checkpoints save every `save_steps` steps. At 10 min/step:
- `save_steps=15` → ~2.5 hours between saves
- Verify with `ls -la <output_dir>/`

## Step Time Stabilization

Early steps show warmup behavior. After step 5-10, times stabilize. Don't rely on first-step timing.

## Cron Monitoring Pattern

For Telegram delivery of training status, use `deliver: "origin,all"` to hit all connected channels including Telegram.