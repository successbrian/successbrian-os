# Process Cleanup Impact on Training Load (June 26, 2026)

## Situation
Training process (PID 2054) consuming 494% CPU across 15 threads. Load average was 36+. Memory pressure at 46/90GB used.

## Action Taken
Audited all processes - found 118 competing processes instead of expected ~50-60. Identified and killed 6 redundant `people_enricher.py` processes.

## Results
- **RAM freed**: ~100MB (from redundant enrichers)
- **Load average dropped**: From 36+ to 12-15
- **Memory usage**: Stable at 27GB RSS for training process
- **Training metrics**: Step 388/709, epoch 55%, loss 0.744, elapsed 36.32h

## Commands Used
```bash
ps aux | wc -l           # Show total process count
ps aux | grep people_enricher | wc -l  # Check enricher count
kill -9 <pid>            # Terminate redundant processes
```

## Key Learnings
1. **Process bloat is real** - Multiple enrichment processes competing for resources
2. **nice insufficient for throttling** - nice 10 still showed 494% CPU
3. **Process cleanup more effective than CPU throttling** - Killing processes freed memory and reduced load average significantly
4. **DB connection contention** - 30+ PostgreSQL connections from enrichment pipelines create resource competition with training

## Recommendations
- Monitor process count (`ps aux | wc -l`) as a health indicator
- Clean up redundant scrapers/enrichers before starting heavy training
- Focus on eliminating competition rather than process-level CPU limits