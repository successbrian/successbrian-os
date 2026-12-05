# Training Progress Verification Pattern - Cron Check (Jul 10, 2026)

## Key Discovery
When performing cron checks on training progress, the `training_state.json` file can be **hours stale** while the training process continues running actively. Always use a triangulation approach.

## Verification Sequence (Execute in Order)

```bash
# 1. Check process is running
pgrep -f train_altair_brain && echo "RUNNING" || echo "STOPPED"

# 2. Get actual step from log (ground truth)
log_file=$(ls -t /home/successbrian/.hermes/profiles/altair/models/altair-brain-v1/train-resume-*.log 2>/dev/null | head -1)
current_step=$(grep -oE '[0-9]+/[0-9]+' "$log_file" 2>/dev/null | tail -1 | cut -d'/' -f1)

# 3. Check state file staleness
state_step=$(jq -r '.step' /home/llm-training/training_state.json 2>/dev/null)
state_mtime=$(stat -c '%Y' /home/llm-training/training_state.json 2>/dev/null)
now=$(date +%s)
age_hours=$(( (now - state_mtime) / 3600 ))

# 4. Verify checkpoint alignment
latest_checkpoint=$(ls -td /home/successbrian/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-* 2>/dev/null | head -1)
checkpoint_step=$(jq -r '.global_step' "$latest_checkpoint/trainer_state.json" 2>/dev/null)

# Report
echo "State file: step $state_step (age: ${age_hours}h)"
echo "Log progress: step $current_step"
echo "Checkpoint: step $checkpoint_step"
```

## Interpretation Rules

| State Age | Log > State | Action |
|-----------|-------------|--------|
| < 1h | false | Training likely stalled - investigate |
| > 1h | true | State stale, training progressing normally |
| any | false | Progress lag - training may be stuck |

## Jul 10, 2026 Example

- State file: step 599 (age: ~16h, from previous run)
- Log progress: step 620 (actual current step)
- Checkpoint: step 615 (last saved at 17:24)
- Process: Running, CPU 434%, RSS 25GB, elapsed 13h 49m

**Conclusion:** State file was stale from earlier training session. Training progressing normally despite stale state file. Log step > checkpoint step indicates steps completed since last save.

## Process Health Check

```bash
# Verify training is actively computing
ps -p $(pgrep -f train_altair_brain) -o pid,percent_cpu,rss,stat,etime

# Expect: CPU 300%+ (16-core Ryzen), RSS 25GB, stat 'Sl'
# CPU < 10% + long elapsed = potential stall
```

## Notes

- Log file uses `\r` (carriage return) for progress bars, so `tail` shows last update
- Each log entry shows `[step_count/709]` format after tqdm progress
- Checkpoint step may lag behind log step by `save_steps` interval (15)