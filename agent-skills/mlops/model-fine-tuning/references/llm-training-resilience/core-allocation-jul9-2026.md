# Core Allocation Performance Notes - July 9, 2026

## Observation
Training Gemma 4-12B on K11-Alpha with all 16 cores:
- Memory usage: 76GB/90GB (high pressure)
- Context switches: 124K+ (thrashing)
- Time per step: ~60-90 minutes
- Process state: Running but slow

## Comparison to Previous Behavior
- Previous runs used 4 cores as baseline
- User noted training was "running much faster" with 4-8 cores before

## Recommendation
Limit training to 4-8 cores when memory pressure is high:
```bash
taskset -c 0-3 python3 training_script.py
# or set in training args
--nproc 4
```

## Why This Matters
With large models (25GB+) and LoRA overhead, having too many parallel threads can cause:
1. Memory bandwidth saturation
2. Context switching overhead
3. Cache thrashing
4. Slower overall throughput

## Hardware Context
- K11-Alpha: 16 cores, 90GB RAM
- Model size: ~25GB base + LoRA overhead
- Training data: 2.67M tokens