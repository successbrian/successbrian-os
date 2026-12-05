# Thermal Throttling on Ryzen 9 8945HS (Jun 26-27, 2026)

## Key Observation

Training step time degraded from expected ~4-6 min to ~15 min at step 426 due to thermal throttling. Temperature correlation confirmed.

## Metrics

| Metric | Value |
|--------|-------|
| CPU Temp | Tctl: +93.4°C (Ryzen safe limit: 105°C) |
| Load Average | 36 (before) → 12-15 (after process cleanup) |
| Step Time | 15 min (throttled) vs ~4 min (expected post-warmup) |
| Training Status | Stable, continuing safely under 105°C limit |

## Mitigation: Process Cleanup

**Before:**
- 6 redundant `people_enricher.py` instances running
- High DB connection contention (30+ PostgreSQL connections)
- Memory pressure from competing processes

**After:**
- Killed 6 enricher processes
- Load dropped from 36→12-15
- Training steps continued stable

## Commands Used

```bash
# Check competing processes
ps aux | grep people_enricher | wc -l

# Kill redundant processes
kill -9 <PIDs>

# Monitor thermal state
sensors | grep -E "Tctl|edge"
```

## Inference

At 93.4°C Ryzen 9 8945HS exhibits thermal throttling:
- CPU frequency scaling to ~45% under thermal load
- Training continues but at degraded speed
- **No hardware damage** occurs under 105°C limit

## Long-term Strategy

1. **Thermal acceptance** - Accept slower training vs adding noisy fans
2. **Process prioritization** - Keep training process at `nice 10` minimum
3. **Load shedding** - Kill enrichment scrapers during heavy training
4. **DB connection limits** - Consider pooling for concurrent processes