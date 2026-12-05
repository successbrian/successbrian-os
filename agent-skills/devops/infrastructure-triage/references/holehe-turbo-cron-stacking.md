# Cron Overlap Without Lock — holehe_turbo Instance Stacking (Aug 10, 2026)

## Symptom

- Load average pinned at **85 on 16 cores** (5x oversubscription). `top` shows 0% idle, no single process >400% — the load is *distributed* across many small processes.
- `ps aux | grep "[h]olehe"` shows **55+ holehe subprocesses** and 9 concurrent `holehe_turbo.py` instances.
- Detection commands:
  ```bash
  ps aux | grep -c "[h]olehe "          # 55+ = stacked
  ps -eo pid,ppid,lstart,cmd | grep "[h]olehe_turbo" | head   # multiple distinct start times = stacking
  uptime                                 # load 85 on 16 cores
  ```

## Root cause

`holehe_turbo.py` runs from system cron **every minute** (`* * * * *`) with **NO lock**. Each instance:
- claims 5 tasks per cycle (`TASKS_PER_CYCLE = 5`)
- fans out to `MAX_CONCURRENT=8` holehe subprocesses (env `HOLEHE_TURBO_WORKERS`, default 8)
- each holehe subprocess runs up to 45s (`--timeout 5` per site, 45s process timeout)

Since each run takes >60s under load, instances stack: minute N's run is still alive when minute N+1 starts. 9 stacked instances × 8 workers = 72 potential subprocesses (55+ observed). The script claims tasks with `FOR UPDATE SKIP LOCKED` so stacking does NOT double-process tasks — but it destroys CPU.

## Fix (cron-safe, verified Aug 10 14:30-14:37)

1. **Serialize the cron with flock** — `flock -n` makes overlapping runs exit immediately:
   ```
   * * * * * flock -n /tmp/holehe_turbo.lock -c "cd /home/people_enricher/scrapers/holehe && HOLEHE_TURBO_WORKERS=4 python3 holehe_turbo.py >> /home/people_enricher/scrapers/holehe/turbo.log 2>&1"
   ```
   Also **cap workers via env var** (`HOLEHE_TURBO_WORKERS=4`) — the script reads it at startup, no code change needed.
2. **Back up the crontab first:** `crontab -l > /tmp/crontab_backup_$(date +%Y%m%d_%H%M%S).txt`
3. **Kill stacked instances** — keep the OLDEST, kill the rest: `kill <pid>` for each extra.
4. **Kill orphans too:** after killing stacked instances, check for `holehe_turbo.py` children with `PPID=1` (orphaned when their parent shell was killed) — they survive the parent's death and keep running with the full 8 workers. `ps -eo pid,ppid,cmd | grep "[h]olehe_turbo.py" | grep python`, kill any with PPID 1.
5. **Verify:**
   ```bash
   ps -eo pid,ppid,cmd | grep "[h]olehe_turbo.py" | grep python   # exactly ONE instance
   ps --ppid <turbo_pid> -o pid,cmd --no-headers | wc -l          # children == worker cap (4)
   uptime                                                          # load drops within minutes: 85 → 35 → 30 observed
   ls -la /tmp/holehe_turbo.lock                                   # lock file exists
   ```
   Wait one cron minute (60s) and re-check that NO second python instance spawned.

## Pitfalls

- **`pkill -f "[h]olehe "` can match your OWN shell command line** — the pattern appears in the command string of the shell running the pkill. The pkill may kill the very shell executing it (observed: command exited with signal -15 mid-run). Use targeted `kill <pid>` on explicitly listed PIDs, or a bracket pattern `[h]olehe` with explicit PID selection.
- The flock lock file persists at `/tmp/holehe_turbo.lock` — verify a new cron minute does NOT spawn a second python instance (the flock chain shows as `/bin/sh` → `flock -n` → `/bin/sh -c` → `python3`; that's ONE logical instance).
- **Same class as deep_research_loop overlap** — any cron job that (a) runs on a short interval AND (b) spawns parallel subprocesses longer than the interval WILL stack without a lock. The flock + worker-cap env combo is the general fix.

## Open decision (asked Brian Aug 10 14:30)

holehe_turbo has a **327K task backlog** (`people.tasks WHERE task_type='holehe_enrich' AND status='pending'`) and now runs 24/7 at 4 workers. Option to cap it to off-peak hours (10pm-8am) to protect daytime CPU for Meghan/DealsDesk. Brian's reply options: "night only" or "keep 24-7".

## Related

- Enrichment pipeline context: `enrichment-pipeline-diagnostics` skill.
- The :30 ecosystem check probes for this in `cron-monitoring-reference` → `references/ecosystem-analysis-check-playbook.md` (section 6: disk/mem/load, section 4: redis-cli push patterns).
