#!/bin/sh
# B22 (cycle 2318): run the node-zero disk guard on a cadence, not
# only when a Spencer cycle or weekly QA happens to run it. The
# guard is read-only toward the box; cleanup stays Brian-gated.
# Exit code is logged, not propagated: cron mail on every critical
# run would repeat an already-alerted state every 20 minutes.
LOG="$HOME/logs/vps-disk-guard.log"
out=$(/usr/bin/python3 "$HOME/successbrian-os/tools/vps_disk_guard.py" 2>&1)
rc=$?
# Rotate at 1MB, keep one generation: */20 cadence is ~72 lines/day,
# unbounded growth would repeat the disk-full class of problem on alpha.
if [ -f "$LOG" ] && [ "$(wc -c < "$LOG")" -gt 1048576 ]; then
  mv "$LOG" "$LOG.1"
fi
printf "%s rc=%s %s\n" "$(date -Is)" "$rc" "$out" >> "$LOG"
exit 0
