# Altair Brain Training Status (June 26, 2026)

## Current State
- **Training run #27**: active
- **Step**: 385 of 709 (54.3%)
- **Epoch**: 0.54 of 1.0
- **Loss**: 0.744 (good convergence)
- **DB elapsed**: 35.09 hours

## Timing Analysis
Checkpoint timestamps (more reliable than DB elapsed):
- Checkpoint 360: Jun 26 00:20
- Checkpoint 375: Jun 26 06:01

**Pace**: 15 steps in 5h 41m = ~22.7 min/step (degraded from earlier ~6-7 min/step)

## Estimated Completion
- **Remaining steps**: ~324
- **Time left**: ~122 hours (~5 days) at current pace  
- **Total runtime**: ~157 hours (~6.5 days)

## Degradation Note
The 22.7 min/step is significantly slower than the ~6-7 min/step logged earlier. Possible causes:
- Memory pressure from 90GB RAM usage
- Thermal throttling on Ryzen 9 8945HS
- PostgreSQL crash at step 307 may have caused state recovery overhead
- No GPU (ROCm 780M hang) forces pure CPU

## Verification
- Process alive: PID 2054, 495% CPU, 23GB RAM
- PostgreSQL: responsive
- Checkpoint 375 saved: 262MB adapter_model.safetensors

## Action Items
1. Let training continue to completion
2. Consider reducing max_length for next run if slowdown persists
3. Monitor for further PostgreSQL connection issues