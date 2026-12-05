# DealsDesk Silent Stall — Sep 19 2026

## Pattern

DealsDesk agent process appears healthy but is COMPLETELY STUCK:
- `systemctl is-active` returns `active (running)`
- Process exists with days-old elapsed time
- **0% CPU for 7+ days** — not hrtimer_nanosleep (that has SOME CPU over time)
- No error logs, no crash output, no exception trace
- `outbox` writes stalled for hours before detection
- **Duplicate writes at identical timestamps** (race condition hint)
- No writes to local SQLite DB

## Detection (one-liner)

```bash
# If dealsdesk_agent.py PID has 0.0 CPU for days, it's stuck:
ps -p $(pgrep -f dealsdesk_agent.py | head -1) -o pid,etime,pcpu,%mem,stat,cmd
# STAT will show Ss (sleeping) — confirm 0.0 in %CPU column
```

## vs. hrtimer_nanosleep Stall

| Signal | Silent Stall (Sep 19) | hrtimer_nanosleep (Sep 5) |
|--------|----------------------|--------------------------|
| CPU over time | 0% (completely frozen) | Some % (blocked on API) |
| Logs | None (dead silence) | Rate-limit / error messages |
| Cause | Deadlock/hang | DeepSeek balance / 429 backoff |
| Fix | kill -9 + restart | kill -9 + restart |

## Fix

```bash
sudo kill -9 $(pgrep -f dealsdesk_agent.py | head -1)
sudo systemctl restart dealsdesk-agent.service  # if exists, or restart python process
# Verify: ps -p <new PID> -o pcpu= should show non-zero after a few cycles
```

## Context

Found during :30 ecosystem analysis Sep 19 2026. Outbox stalled since 16:00 (3.5h gap). 14 outbox messages in 24h (down from 15 yesterday). Last writes were duplicate "Oculink under $250" entries at identical timestamps (16:00:05.596686, 16:00:05.539713) — suggests write race before stall.
