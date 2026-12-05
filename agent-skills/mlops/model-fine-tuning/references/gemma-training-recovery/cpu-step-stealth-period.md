# CPU Training Step Stealth Period Pattern (Jul 9, 2026)

When training Gemma 4 12B on CPU with max_length=1536, there's an initial period where the process appears stuck but is actually computing.

## Symptoms

- Progress bar shows `0/709` (or similar) for 10-30 minutes
- Process memory: 25GB+ RSS (model loaded)
- CPU usage: 300%+ on 16-core system
- No output in logs during this period
- Process status: `Sl` (sleeping but interruptible)

## Timeline on Ryzen 9 7950X (16 cores)

| Phase | Duration | What's happening |
|-------|----------|------------------|
| Model load | 5-10 min | Base model + PEFT adapter into RAM |
| Step 0 init | 15-30 min | First forward/backward pass, optimizer init |
| First checkpoint | ~10 min after start | Save to disk, trainer_state.json updates |
| Subsequent steps | 2-3 min each | Steady progress thereafter |

## Verification Commands

```bash
# Check process health
ps -p PID -o pid,%cpu,etime,rss,stat
# Good sign: 300%+ CPU, 25GB+ RSS, status 'Sl'

# Check trainer state file mtime (should update)
stat -c '%y %n' /home/llm-training/training_state.json
# Watch: mtime should advance at logging_steps intervals

# Check process I/O (indicates activity)
cat /proc/PID/io | awk '/read_bytes|write_bytes/ {print}'
# read_bytes fluctuates during computation
# write_bytes increases at checkpoint save

# Watch I/O in loop
while true; do
  pid=$(pgrep -f resilient_train)
  [ -z "$pid" ] && echo "Not running" && break
  read_b=$(awk '/read_bytes/ {print $2}' /proc/$pid/io)
  write_b=$(awk '/write_bytes/ {print $2}' /proc/$pid/io)
  echo "$(date +%H:%M): R=$((read_b/1024/1024/1024))GB W=$((write_b/1024/1024))MB"
  sleep 60
done
```

## Key Insight

The `logging_steps` parameter (default 5-15) determines when progress appears. With `logging_steps=5` and 2-min steps, expect updates every 10-15 minutes. The first `on_log` callback fires after `logging_steps` forward steps, not at step 0.

## Recommendation

For debugging: use `logging_steps=1` to get immediate feedback. For production: use `logging_steps=10` or higher to reduce I/O overhead.