#!/bin/bash
# cron_wrap.sh SLUG [VAR=val ...] CMD [ARGS...]
#
# Brian's 2026-10-26 ruling: all boxes/jobs/workers report in to Lyra via
# successbrian_os.clerk_checkins. This wrapper is the shared choke point
# for system-cron entries: it runs the command EXACTLY as given (argv
# exec, no shell re-parse), times it, files one pulse row
# (source cron:<slug>, metrics {exit_code, duration_s}) through
# cron_pulse_once.py, and exits with the command's own exit code.
# A pulse failure never changes the wrapped command's result.
slug="$1"; shift
while [[ "$1" =~ ^[A-Za-z_][A-Za-z0-9_]*= ]]; do export "$1"; shift; done
start=$(date +%s)
"$@"
rc=$?
dur=$(( $(date +%s) - start ))
/usr/bin/python3 /home/successbrian/successbrian-os/tools/cron_pulse_once.py \
  "cron:$slug" "cron job $slug finished rc=$rc in ${dur}s" \
  "{\"exit_code\": $rc, \"duration_s\": $dur}" >/dev/null 2>&1
exit $rc
