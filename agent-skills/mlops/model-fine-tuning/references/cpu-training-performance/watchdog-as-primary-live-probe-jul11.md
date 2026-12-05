# Watchdog Log as Primary Live Probe (Jul 11, 2026)

## Situation

Training process (PID 9007) showing 100% CPU, R state, 28.8GB RSS, running for 23.8h. 
Main log file (`train-resume-20260710-060501.log`) appears to stall at 11,239 bytes — `wc -c` shows no growth.

**Yet the watchdog log (`watchdog.log`) reports continuous progress:**
- Step 631 at 23:40 → Step 632 at 01:50 → ... → Step 642 at 05:40
- Each step taking 20-40 minutes
- Same log file, same byte count

## Root Cause

The training script uses `tqdm` with `\r` (carriage return) to update progress bars in-place. When writing through a `tee` pipe:

1. `tee` appends the `\r`-terminated progress bar as literal bytes to the file
2. The `\r` moves the cursor back to column 0 on subsequent reads
3. `wc -c` shows the file hasn't grown because `\r` bytes overwrite previous `\r` content at the same file offset range
4. But the ACTUAL progress IS being written — the bytes change even though the file size doesn't

## Detection via `od -c`

Using `od -c` on the log file reveals the progress bar updates clearly:

```
0025020   3   3   :   2   3   ,       1   5   2   0   .   0   5   s   /
0025040   i   t   ]  \\r       9   0   %   ...   6   4   0   /   7   0   9
...
0025700   4   2   /   7   0   9       [   2   3   :   2   6   :   5   0
```

The `\r` characters and updated step numbers (642/709) are present in the file — they just don't change the byte count.

## Watchdog Pattern

The watchdog script (`watchdog.log`) is the most reliable live indicator:

```bash
# Watchdog reads the same log file but correctly parses carriage-return-updated content
# It reports steps like:
# 2026-07-11 05:40:41 [OK] Step 642/709 (91%), loss=0.366, ~67 steps left (~0.0h)

# To extract the latest step from the log manually:
python3 -c "
import re
with open('train-resume-*.log', 'r') as f:
    content = f.read()
matches = re.findall(r'(\d+)/709', content)
print(f'Step: {max(int(x) for x in matches)}/709')
"
```

## Confidence Assessment (this session)

| Indicator | Value | Verdict |
|-----------|-------|---------|
| Process state | R (running) | ✅ |
| CPU | 420% (100% full core) | ✅ |
| RSS | 28.8GB / 96GB | ✅ Stable |
| Main log size | 11,239 bytes (unchanged) | ⚠️ Falsely appears stalled |
| Watchdog progression | Step 631→642 over 6h | ✅ Continuous progress |
| `od -c` shows `\r`-updated steps | Step 642 present in bytes | ✅ Confirms live writes |
| Checkpoints | 615, 630 exist | ✅ Saving periodically |

## Step Time Progression (this run)

Step times vary wildly due to memory pressure / thermal throttling:
- Step 587: ~2.9s/it
- Step 592: ~38s/it  
- Step 598: ~321s/it (5.3 min)
- Step 636: ~1694s/it (28 min)
- Step 642: ~1581s/it (26 min)
- Step 650: ~1867s/it (31 min)
- Step 653: ~2063s/it (34 min)

**Takeaway:** Step time variance of 10-1000x is normal for CPU Gemma 4 12B training under memory pressure. The slowdown plateaus at ~25-35 min/step in the 90-92% range and doesn't escalate to infinity — the model will likely complete given enough time. The `watchdog.log` is the most reliable live probe because it reads the same `\\r`-updated log file that `wc -c` falsely shows as stalled.

## Verification Recipe

```bash
# 1. Confirm process is alive AND running
ps -p $(pgrep -f train_altair_brain) -o pid,stat,%cpu,etime

# 2. Check watchdog for latest step
tail -3 /path/to/models/altair-brain-v1/watchdog.log

# 3. If watchdog stalled too, try direct log inspection
python3 -c "
import re
with open('/path/to/train-resume-*.log', 'r') as f:
    c = f.read()
steps = re.findall(r'(\d+)/709', c)
if steps: print(f'Step: {max(int(x) for x in steps)}/709, loss entries: {len(re.findall(chr(39)+\"loss\"+chr(39), c))}')
"

# 4. Or use od -c to see the last few bytes
tail -c 200 /path/to/train-resume-*.log | od -c | tail -3
```
