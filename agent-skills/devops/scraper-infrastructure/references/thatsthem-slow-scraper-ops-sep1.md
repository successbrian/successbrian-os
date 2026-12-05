# That's Them slow scraper — Sep 1, 2026 (daemon-persistence fix)

## Root cause: cron-session teardown reaps `nohup` daemons

The watchdog cron restarts `thatsthem_slow_scraper.py --immediate` whenever it's down,
but the scraper kept dying between watchdog runs. Three launch methods, three outcomes:

| Launch method | Lifespan | Evidence |
|---|---|---|
| `nohup ... &` (established pattern) | ~14 min | logged 07:02→07:16, then silent stop; no error in log, no OOM (71Gi free) |
| `background=true` terminal tool | 14 s | exit `-1` (= SIGHUP); stopped mid-COUNT before logging "Pending leads" |
| `subprocess.Popen(..., start_new_session=True)` via `execute_code` | ✅ survives | alive at 3m47s, session leader (`SID == PID`, stat `Ss`) |

**Mechanism:** `nohup` only ignores SIGHUP — it leaves the process in the parent's
process group, so Hermes cron-session teardown's process-group cleanup still reaps it.
`background=true` dies even faster (process-manager recycle). `setsid` (a new session +
new process group) fully detaches the daemon.

## The fix (exact)

```python
import subprocess
logf = open('/home/successbrian/thatsthem_alpha.log', 'wb')   # 'wb' truncates like `>`
p = subprocess.Popen(
    ['python3',
     '/home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py',
     '--immediate'],
    stdout=logf, stderr=subprocess.STDOUT,
    stdin=subprocess.DEVNULL,
    start_new_session=True,
    cwd='/home/successbrian', close_fds=True,
)
```

Verify: `ps -o pid,sid,etime,stat -p <pid>` → healthy = `SID == PID`, stat `Ss`.

## State (Sep 1, ~08:35 CDT)

- Running: PID 48491, session leader, in 24/7 loop, 0 pending leads.
- Source counts: hawaii 12,260 / hot_list 4,511 / nutrition_networkers 2,371 (19,142 total).
- Phone-only + has-name leads: **11,711 — all already flagged `thatsthem_scraped`, still no email.**

The "0 pending" is a **drained/exhausted queue, not an empty one**. All 11,711 phone-only
leads have been marked scraped (one-pass design marks them done even on `http_403`/`error`/
`not_found`), yet none gained an email. The 2,380 `http_403` + multi-writer status
contamination detail is already documented in the SKILL.md pitfalls and `thatsthem-slow-scraper-ops-aug30.md`.

## Action item for Brian

Re-queue the ~2,380 `http_403` leads (clear the `thatsthem_scraped` flag or add a retry
counter) once That's Them blocks subside, and add retry-on-403/error to the scraper so
transient blocks don't permanently burn leads.
