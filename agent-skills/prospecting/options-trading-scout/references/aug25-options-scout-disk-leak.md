# Aug 25, 2026 — options_scout Cycle Disk Leak (42GB)

## What Happened
- `options_scout_cycle*` directories accumulating in `/home/successbrian/`
- Cycles 54, 60, 64, 69, 72, 80, 81 = ~42GB total
- Each cycle creates a `repos/` directory with 200-350 cloned GitHub repos
- No retention/cleanup logic in the cron job
- Disk hit 80% (1.4T/1.8T), drain rate ~47GB/day

## Cycle Sizes
| Cycle | Size | Date | Notes |
|-------|------|------|-------|
| 54 | 1.4GB | Aug 20 | Early cycle, small |
| 60 | 2.5GB | Aug 21 | |
| 64 | 11GB | Aug 21 | Large |
| 69 | 2.9GB | Aug 24 | |
| 72 | 16GB | Aug 24 | Largest (299 repos) |
| 80 | 5.1GB | Aug 25 | |
| 81 | 3.9GB | Aug 25 | Latest |

## Root Cause
The options-trading-scout cron clones 100-350 repos per cycle into `options_scout_cycleNN/repos/` and never cleans up. The cycle script is designed to be stateless but leaves the entire working directory behind.

## Fix Applied (Aug 25)
```bash
# Kept only most recent 2 cycles (80, 81)
rm -rf /home/successbrian/options_scout_cycle54
rm -rf /home/successbrian/options_scout_cycle60
rm -rf /home/successbrian/options_scout_cycle64
rm -rf /home/successbrian/options_scout_cycle69
rm -rf /home/successbrian/options_scout_cycle72
# Freed ~37GB, disk 80% → 78%
```

## Permanent Fix Needed
Add retention logic to the options-trading-scout cron script:
1. After each cycle, delete cycles older than N (recommend N=2)
2. Or clone to a temp directory and only keep `netnew.json` / `inserted.json` / `candidates.json` artifacts
3. Or run cleanup as a post-cycle step in the same cron job

## Verification
```bash
# Check disk usage
du -sh /home/successbrian/options_scout_cycle*

# Count cycles
ls -d /home/successbrian/options_scout_cycle* | wc -l

# Disk free
df -h /
```

## Related
- `deepseek-standing-order` — simultaneous cron quota exhaustion (Aug 25)
- `cron-monitoring-reference` — gateway cleanup & daily recon fix (Aug 25)