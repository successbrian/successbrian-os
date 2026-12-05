# Open File Descriptor Count as Training Health Signal

## Observation (Jul 11, 2026)

When training a Gemma 4 12B model on CPU, a healthy process typically has **very few open file descriptors** (7 observed), while an unhealthy/stuck process may show no fd activity change over time.

## Health Signal Table

| Signal | Healthy | Stalled/Crashed |
|--------|---------|-----------------|
| fd count | Low & stable (~7) | Same — not conclusive alone |
| fd type | `/dev/kfd`, `/dev/dri/renderD128` (ROCm probe even with `--cpu`), pipe to stdout, socket | Same — process may appear normal |
| I/O change | `rchar/wchar` increases over 60s | No change in `/proc/PID/io` |
| CPU % | 200-500%+ | Near 0% (sleeping/stopped) |
| Process state | `R` (running) | `S` (sleeping), `T` (stopped), `Z` (zombie) |

## Diagnostic Command

```bash
# Quick fd count + type check
ls -la /proc/$(pgrep -f train_altair_brain)/fd/ | wc -l
ls -la /proc/$(pgrep -f train_altair_brain)/fd/

# ROCm probe check even with --cpu flag
ls -l /proc/$(pgrep -f train_altair_brain)/fd/ | grep -E 'kfd|dri|render'
```

## When to Worry About Low FD Count

- **Never alone** — a process with 7 fds including `/dev/kfd` + a stdout pipe is normal for CPU training
- **Combine with I/O check** — if `rchar` unchanged for 5+ minutes AND CPU < 10%, THEN investigate
- **Open sockets** — fd 3 is a socket (possibly for PyTorch distributed/TCP store); this is normal

## What's Normal (observed Jul 11)

| FD | Target | Type | Purpose |
|----|--------|------|---------|
| 0 | /dev/null | stdin | No input expected |
| 1 | pipe:[...] | stdout | Training log output |
| 2 | pipe:[...] | stderr | Error output |
| 3 | socket:[...] | TCP | PyTorch TCP store / distributed init |
| 4 | /dev/kfd | char | ROCm kernel driver probe (even with --cpu) |
| 5 | anon_inode:[eventfd] | event | PyTorch async event |
| 8 | /dev/dri/renderD128 | char | ROCm render node probe (even with --cpu) |

**Note (Jul 11):** Finding `/dev/kfd` and `/dev/dri/renderD128` open despite `--cpu` flag is expected — ROCm PyTorch probes hardware at startup even when `use_cpu=True`. This does NOT indicate GPU usage; it's a startup probe that stays open. About ~200MB additional RSS from loaded ROCm libraries.

## Reference

- `cpu-training-performance` skill: "ROCm Device Handles Open Despite --cpu Flag" section
- `cpu-training-performance` skill: "Trainer State Can Lag Behind Actual Progress" section
