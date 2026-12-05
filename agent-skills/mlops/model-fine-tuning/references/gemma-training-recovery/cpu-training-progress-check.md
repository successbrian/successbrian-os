# CPU Training Progress Verification

When training on CPU with long step times (15+ min/step), logs and progress bars are misleading. Use this verification pattern:

```bash
# Find the actual python process (not bash wrapper)
PYTHON_PID=$(pgrep -P $PID python3.12 2>/dev/null || echo $PID)

# Check memory - 25GB+ indicates model is loaded
RSS_KB=$(cat /proc/$PYTHON_PID/status 2>/dev/null | grep VmRSS | awk '{print $2}')
RSS_GB=$((RSS_KB / 1024 / 1024))

# Check I/O - read_bytes ~20GB (model load), write_bytes increases during checkpoints
cat /proc/$PYTHON_PID/io | grep -E "read_bytes|write_bytes"

# Check training_state.json (if SaveCallback writes to BASE_DIR)
cat /home/llm-training/training_state.json

# Check for new checkpoint creation
ls -td /home/llm-training/models/altair-brain-resilient/checkpoint-* | head -1
```

## Key Indicators

| Condition | Meaning |
|-----------|---------|
| RSS < 20GB | Model not loaded or process hung |
| read_bytes ~20GB, write_bytes ~0.2MB | Step in progress (no checkpoint yet) |
| write_bytes increasing | Checkpoint being written |
| training_state.json step > checkpoint | Step completed but not yet saved |

## Progression Detection

```bash
# Monitor mtime of trainer_state.json
watch -n 30 'stat -c %y /home/llm-training/models/altair-brain-resilient/checkpoint-*/trainer_state.json'
```

If mtime changes, training is progressing even if logs appear silent.