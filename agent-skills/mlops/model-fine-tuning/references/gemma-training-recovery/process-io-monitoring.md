# Process I/O Monitoring for Long-Running Training

## Quick Check Pattern
```bash
# Check all training processes
ps aux | grep train_altair_brain | grep -v grep

# Get PIDs
pgrep -f train_altair_brain

# Check I/O for each PID
for pid in $(pgrep -f train_altair_brain); do
    echo "PID $pid:"
    cat /proc/$pid/io | grep -E "read_bytes|write_bytes"
done
```

## Python Monitoring Script
```python
import os
import time

def monitor_training(pid, minutes=10):
    """Monitor training process I/O for progress indication."""
    for i in range(minutes):
        io_path = f"/proc/{pid}/io"
        if os.path.exists(io_path):
            with open(io_path) as f:
                for line in f:
                    if 'read_bytes' in line:
                        read_gb = int(line.split()[1]) / (1024**3)
                    if 'write_bytes' in line:
                        write_mb = int(line.split()[1]) / (1024**2)
            print(f"[{i*60}s] read={read_gb:.1f} GB, write={write_mb:.1f} MB")
        else:
            print("Process died")
            break
        time.sleep(60)
```

## Expected Patterns

### GPU Training (Working)
- read_bytes: 20-30 GB (model loads to VRAM)
- write_bytes: Rapid increase every checkpoint (every 15 steps)
- Process exits cleanly after max_steps

### GPU Training (ROCm Crash)
- read_bytes: 20-25 GB then stops
- write_bytes: Stuck at 0.2-1.0 MB
- Process dies with exit code -11 (SIGSEGV)

### CPU Training (Working - Very Slow)
- read_bytes: 20-30 GB (model in RAM)
- write_bytes: Slow increase (one checkpoint every 5-10 min)
- VmRSS: 25GB+ stable
- Estimated 2+ seconds per step for 12B model

### CPU Training (Stuck/Hung)
- write_bytes: No increase for 10+ minutes
- Check trainer_state.json mtime - if not updating, training hung
- Process may still show "R" (running) but not making progress

## Real-Time Progress Detection
```bash
# Wait for trainer state update (indicates checkpoint save)
while true; do
    stat -c %Y /path/to/checkpoint-N/trainer_state.json
    sleep 30
done

# Watch for new checkpoints
watch -n 30 'ls -dt checkpoint-* | head -1'
```

## Log Buffering Warning

Progress bars (`tqdm`) write `\r` (carriage return) which overwrites in log files. Real progress appears as:
- Newline-terminated lines at `logging_steps` intervals
- Checkpoint save messages (newline-terminated)
- Use `stdbuf -oL cat` or `PYTHONUNBUFFERED=1` for line-buffered output