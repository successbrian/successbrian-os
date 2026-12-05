# Speed Acceleration Observation (Jun 22, 2026)

## Observation
Gemma 4 12B CPU training accelerated ~2x after ~100 steps:
- Steps 0-100: 7-11 min/step
- Steps 100-150+: ~4-5 min/step (15.6 steps/hour)

## Verification Method
When training appears stalled:
1. Check DB: `SELECT step, elapsed_hours FROM altair.training_runs WHERE id=X`
2. Wait 2 minutes
3. Check DB again - if step advanced, training is healthy

## Process Signs
- CPU % steady (~580-600%)
- Memory stable (~26GB RSS)
- Threads in `futex_wait` and `kfd_wait` - normal for CPU training
- Checkpoints saved every 15 steps regardless of speed

## Status at Time of Observation
- Step 152/2097 (21% complete)
- Epoch 21.3%
- Loss 0.96 (dropped from 1.34)
- Elapsed 9.7h
- ETA ~125 more hours (4.3 days remaining)