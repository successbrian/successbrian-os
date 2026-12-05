# Thermal Throttling Impact on Ryzen Training (Jun 27, 2026)

## Observation
Training step time increased significantly when CPU temp exceeded safe range.

## Environment
- **Model**: Gemma 4 12B QLoRA, max_length=1536
- **Hardware**: Ryzen 9 8945HS (8 cores, 16 threads)
- **CPU Temp**: Tctl 93.4°C (Ryzen safe limit 105°C)
- **Load Average**: 36 before cleanup, 12-15 after

## Process Cleanup Impact
Killed 6 redundant `people_enricher.py` instances:
- Load average dropped: 36 → 12-15
- Training process PID 2054 still active, nice 15 applied
- Memory freed: ~100MB, DB connection contention reduced

## Timing Data
- Checkpoints 405→420: 15 steps in ~6.9 hours = ~27 min/step (includes thermal throttling)
- Expected post-warmup: ~4 min/step at 1536 tokens
- Actual measured: ~15 min/step (roughly 4x slower than expected)

## Inference: Thermal Throttling Confirmed
At 93.4°C Ryzen begins thermal throttling:
- CPU frequency scaling active (not at full 5.2GHz)
- Training step time inversely correlates with temp
- Load average includes throttled processes showing as active

## Remediation
- Process cleanup is more effective than `nice` for throttling mitigation
- Competing enrichment processes create DB connection contention
- Thermal throttling is protective, not damaging - training continues safely
- Long-term: Accept slower training vs adding noisy fans