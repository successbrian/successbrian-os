# Sep 1 2026 — MSV systemd fleet restart + Vera manual restart

## MSV fleet architecture correction
- Workers run as **system-level** systemd units, not user-level.
- Units: `msv-scraper@.service` (20), `msv-firefox@.service` (4), `verified-msv-scraper@.service` (8).
- Restart requires `sudo systemctl restart ...` (user-level `--user` returns "Unit not found").
- `production_reactions.py` was updated to prefer `sudo systemctl restart` before falling back to `pgrep`/`kill`.

## Duplicate process cleanup
- Both systemd units and stray `nohup` launches were running simultaneously (48 standard + 8 firefox + 8 verified = 64 processes for 32 expected slots).
- Cleanup pattern:
  1. Get canonical PIDs: `systemctl status msv-scraper@*.service | grep Main PID`
  2. Get all PIDs: `ps -eo pid,args | grep "msv_scraper.py --id=" | grep -v grep`
  3. Kill strays: PIDs not in canonical set
  4. Restart fleet via systemd

## Firefox sandbox failure
- `msv-firefox@2.service` crashed with `CanCreateUserNamespace() unshare(CLONE_NEWPID): EPERM` + `Timeout 180000ms exceeded`.
- Root cause: Firefox sandbox cannot create user namespace under systemd.
- Fix applied: `sudo systemctl stop msv-firefox@2.service` to break auto-restart loop.
- Fleet continues with 3 Firefox + 20 standard + 8 verified workers.

## Vera worker — no systemd unit
- `vera_enricher.service` does not exist in system or user level.
- Unit file exists at `/home/people_enricher/systemd/vera-enricher.service` but is root-owned, not installed.
- `production_reactions.py` updated to: TERM old PID, then `nohup` spawn fresh process.
- Vera exits cleanly when `people.tasks` has 0 pending `vera_enrich` tasks (5 empty cycles → graceful exit). This is expected, not a crash.

## Alert state
- `msv_lookup_throughput` alert (id 220) was acknowledged manually after fleet restart confirmed healthy.
- All other alerts were already acknowledged from earlier cycles.
- Engine now reports "No active alerts." after deduplication/ack cleanup.