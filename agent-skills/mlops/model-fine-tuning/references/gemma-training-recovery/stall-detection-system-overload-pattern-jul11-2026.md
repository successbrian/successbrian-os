# Stall Detection: Process Running But No Forward Progress (Jul 11, 2026)

## Scenario

Training process shows:
- **PID alive** for hours
- **High CPU** (300-400%)
- **High RSS memory** (25-30GB)
- **No new checkpoints created** for 6+ hours
- **No log output** for extended period
- **Process status: Tl** (stopped + multi-threaded)

This indicates the process is **alive but stalled** due to system resource exhaustion (full swap, massive I/O wait, or kernel-level blocking).

## Detection Pattern (Jul 11, 2026 Session)

```bash
# 1. Check process status - 'Tl' means stopped + multi-threaded
ps -p $PID -o pid,stat,etime,rss,cmd

# 2. Verify checkpoint progression
ls -td checkpoint-*/ | head -1
stat -c %y checkpoint-N/trainer_state.json

# 3. Check swap space
free -h | grep Swap

# 4. Check system load
uptime | grep -oE 'load average: [0-9.]+'
```

## Signal Interpretation

| Signal | Meaning |
|--------|---------|
| STAT=T | Process is STOPPED (not computing) |
| STAT=l | Multi-threaded |
| Swap full (1.9/1.9GB) | Memory pressure causing thrashing |
| Load average 96-101 | System overloaded |
| Steps 600+ on CPU | Exponential slowdown hitting resource limits |

## Correlation with System State (Jul 11, 2026)

The stall correlated with:
- 41 stuck Postgres queries on people_unified (killed by librarian)
- Full swap space (1.9GB)
- Load average 96-101
- Training process competing with DB queries for all CPU

**Root cause**: Systemic overload event where training + database queries saturated all resources.

## Verification: Training Still Needs Attention

If process shows Tl status with hours of elapsed time:

1. **Training is stalled**, not progressing
2. **Check system resources** (swap, load, other processes)
3. **Consider killing gracefully** if swap full and no I/O possible
4. **Restart after system recovery** with `--no_log_to_db` to prevent DB contention

## Action Pattern

When detecting stalled training due to system overload:

```bash
# Check if system can recover
if [ "$(free -h | awk '/Swap/{print $3}' | tr -d 'G')" -eq "$(free -h | awk '/Swap/{print $2}' | tr -d 'G')" ]; then
    echo "SWAP FULL - Training cannot progress"
    # Kill process to free memory
    kill -9 $PID
fi

# Clear hung Postgres queries before restart
# (Handled by librarian, but verify)
ps aux | grep postgres | grep -c 'idle in transaction'
```