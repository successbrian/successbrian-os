# Memory Pressure Mitigation for Training on K11-Alpha

## Problem (Observed July 2026)

Training processes killed with SIGKILL (-9 exit code) despite appearing healthy. Root cause: Firefox Playwright bots consuming 58GB swap, aggressive OOM killer terminates memory-intensive training processes.

## Detection

```bash
# Check memory pressure
free -h
swapon -s  # Look for high swap usage (>50GB)

# Top 5 memory consumers
ps aux --sort=-%mem | head -6
```

**Red flag**: Swap usage > 50GB indicates bots are pressure-cooking memory.

## Mitigation Strategies

### 1. Disable Swap Before Training
```bash
sudo swapoff /swapfile
```

### 2. Use --cpu Flag
CPU training reduces peak memory vs GPU training. GPU mode maps VRAM through ROCm which can cause OOM when swap is full.

```bash
# Instead of --gpu (which maps VRAM through ROCm)
python3 train_altair_brain.py --cpu --no_log_to_db
```

### 3. Single-Process Tokenization
Multi-process tokenization (`num_proc=8`) can cause processes to hang/die after ~30 minutes. Use single-process mode:

```python
tokenized_dataset = dataset.map(
    tokenize_fn,
    num_proc=0,  # Single process - more stable
    ...
)
```

### 4. Memory-Constrained Training
For systems with limited RAM, add memory limits:

```bash
# Limit Python to 20GB RAM
ulimit -v 20971520  # 20GB in KB
python3 train_altair_brain.py --cpu
```

## Observed Behavior

- GPU training: ~5 GB read to load model, then crash
- CPU training: Stable but requires 8-12 GB RAM
- With Firefox bots: Training processes killed within 5-10 minutes of peak memory usage
- Without swap: Training processes survive longer but may still hit OOM if RAM unavailable