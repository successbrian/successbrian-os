# CPU Step Exponential Slowdown Pattern (Jul 10, 2026)

## Observation
On CPU-only Gemma 4-12B training with LoRA, step times grow exponentially after step ~600:
- Step 587: 2.87s/it
- Step 590: 5.80s/it
- Step 599: 399s/it (~6.6 minutes)
- Step 615: ~400s/it and climbing

## Detection
Log shows progression: `615/709 [12:15:44<42:33:21, 1665s/it]`

## Root Cause
Memory pressure on Alpha system (Ryzen 9 7840U, 90GB RAM, swap full at 1.9GB). Training + concurrent DB queries consuming all available memory, causing kernel page thrashing.

## Risk Assessment
- Steps > 600 on CPU can experience exponential slowdown
- If step time > 800s/it, training may stall or crash
- High memory pressure (RSS 27GB, swap full) = resource exhaustion approaching

## Intervention Options
1. **Graceful pause:** Kill process and resume later when system is less loaded
2. **Resource isolation:** Stop competing processes (Postgres queries) during training
3. **Continue monitoring:** Training may complete but very slowly

## Related
- See `stall-detection-jul10-2026.md` for stall detection signals
- See `training_state-json-resume-starting-point-jul10-2026.md` for state file staleness pattern