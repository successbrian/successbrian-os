# Process Status Codes in Training Context

## Linux Process States (from `ps -o stat`)

When checking training process status, understand what each character means:

| Code | Meaning | Training Implication |
|------|---------|---------------------|
| `R` | Running | Process executing, normal |
| `S` | Sleeping | Waiting, normal for I/O |
| `D` | Uninterruptible sleep | I/O wait, usually bad sign |
| `T` | Stopped | **Process paused, NOT computing** |
| `t` | Tracing stop | Debugger attached |
| `X` | Dead | Zombie process |
| `Z` | Zombie | Defunct process, should be cleaned |

## Multi-threading Indicators (lowercase letters)

| Code | Meaning |
|------|---------|
| `+l` | Multi-threaded (uses CLONE_THREAD) |
| `+L` | Multi-threaded, pinned to memory |

## Critical Pattern: `Tl` Status

On Jul 11, 2026, training process 9007 showed status `Tl`:
- **`T`** = Stopped - process is NOT actively computing
- **`l`** = Multi-threaded

**Implication:** High CPU percentage in `ps` output can be misleading. When a process is stopped (T), it cannot execute instructions regardless of CPU% shown. The 300%+ CPU shown was the state **before** the process was stopped by the kernel due to memory pressure.

## Detection Commands

```bash
# Get full process status details
ps -p $PID -o pid,stat,wchan,etime

# wchan shows what kernel function process is waiting on
# For stopped processes, this helps identify why

# Check if process is actually running (not stopped)
ps -p $PID -o stat | grep -q 'R' && echo "RUNNING" || echo "STOPPED_OR_SLEEPING"
```

## Recovery for Stopped Training

If training shows `T` status:
1. Check swap space: `free -h`
2. Check load average: `uptime`
3. If swap full or load > 50: system is overloaded
4. Kill process to free memory: `kill -9 $PID`
5. Resolve root cause (Postgres queries, other memory hogs)
6. Restart with `--no_log_to_db` to reduce memory pressure