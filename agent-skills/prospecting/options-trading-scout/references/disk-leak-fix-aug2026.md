# Options Trading Scout Disk Leak Fix (Aug 2026)

## Issue
The options-trading-scout cron was creating accumulating directories in `/home/successbrian/` named `options_scout_cycleNN/` each containing a `repos/` subdirectory with 200-350 cloned GitHub repos. No cleanup logic existed, causing disk usage to grow ~47GB/day.

## Impact
- Cycle sizes: 54(1.4GB) → 60(2.5GB) → 64(11GB) → 69(2.9GB) → 72(16GB) → 80(5.1GB) → 81(3.9GB)
- Total accumulated: ~42GB from cycles 54-81
- Disk usage: 80% (1.4T/1.8T)

## Fix Applied (Aug 25, 2026)
```bash
# Kept only most recent 2 cycles (80, 81)
rm -rf /home/successbrian/options_scout_cycle54
rm -rf /home/successbrian/options_scout_cycle60
rm -rf /home/successbrian/options_scout_cycle64
rm -rf /home/successbrian/options_scout_cycle69
rm -rf /home/successbrian/options_scout_cycle72
# Freed ~37GB, disk 80% → 78%
```

## Permanent Fix Required
Add retention logic to the options-trading-scout cron script:
1. After each cycle, delete cycles older than N (recommend N=2)
2. Or clone to a temp directory and only keep artifact files (netnew.json, inserted.json, candidates.json)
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