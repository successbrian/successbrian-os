# Multi-Location Checkpoint Discovery Pattern

When training status appears incomplete or process search finds nothing, check multiple locations. Different training scripts use different output directories.

## Primary Locations

```bash
# Profile-specific model directory (standard training)
ls -d ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-* 2>/dev/null | sort -V

# Resilient training directory (CPU-only, no DB crash risk)
ls -d /home/llm-training/models/altair-brain-resilient/checkpoint-* 2>/dev/null | sort -V

# Backup location
ls -d /home/llm-training/models/altair-brain-resilient.bak/checkpoint-* 2>/dev/null | sort -V
```

## Log File Locations

```bash
# Standard training logs
ls -la ~/.hermes/profiles/altair/models/altair-brain-v1/*.log 2>/dev/null

# Resilient training logs (CPU-only) - newer naming pattern
ls -lat /home/llm-training/logs/cpu_train_v*.log /home/llm-training/logs/cpu_train_*.log 2>/dev/null | head -10

# General training logs
ls -la /home/successbrian/.hermes/profiles/altair/models/*/train-*.log 2>/dev/null
```

## Process Discovery Across Locations

When searching for training processes, use multiple patterns:

```bash
# Original training script
ps aux | grep -E "train_altair_brain|train.*gemma" | grep -v grep

# Resilient/CPU training scripts  
ps aux | grep -E "resilient_train|cpu_train|train.*cpu" | grep -v grep

# Any Python with training
ps aux | grep -E "python.*train" | grep -v grep

# Check for the actual compute work
pgrep -la python | grep -E "train|cpu_train"
```

## Cross-Reference Verification

The `librarian_state.json` auto-resolved the pattern on Jul 7, 2026:
- "Cleaned up 3 stale training runs (44,45,46) — marked failed_crashed after Postgres connection death"
- "Last checkpoint: step 585 from July 5. Training NOT currently running."

Check for librarian state summary:
```bash
cat ~/.hermes/profiles/altair/models/altair-brain-v1/librarian_state.json 2>/dev/null
cat ~/.hermes/profiles/altair/models/altair-brain-v1/daily_accomplishments.json 2>/dev/null
```

## Interpretation Guide

| Signal | Meaning |
|--------|---------|
| No process found, checkpoint exists | Training crashed or completed |
| Log mtime recent, no new checkpoint | Training hung or incremental progress |
| Multiple checkpoint directories | Need to find highest step across all |
| DB step > filesystem step | Crash before checkpoint save |

## Quick Status Summary (all locations)

```bash
# Find all trainer_state.json files and their global_step
find /home -name "trainer_state.json" -mmin -1440 2>/dev/null -exec sh -c 'echo "{}:"; python3 -c "import json; d=json.load(open(\"{}\")); print(f\"  step {d[\"global_step\"]} - mtime $(date -d @$(stat -c %Y \"{}\") +%b\\ %d\\ %H:%M)\" 2>/dev/null || echo "  (read error)"' \;
```

## Stalled Training Detection

A training process is likely stalled if:
1. Process exists (`ps aux | grep train`)
2. No log lines added in last 10 minutes (`stat -c %Y` on log file)
3. No new trainer_state.json mtime updates (check all locations)
4. Memory is stable (not growing) but CPU is non-zero

If training is truly stalled, the last step in trainer_state.json won't advance and no new checkpoints will be written.