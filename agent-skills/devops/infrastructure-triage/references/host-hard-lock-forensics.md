# Host Hard-Lock / Power-Cycle Forensics (Aug 18, 2026)

When Brian reports "alpha was down or locked up", the box is back up but nothing cleanly
explains why. A hard freeze leaves no single smoking-gun line — triangulate across journald
and wtmp.

## Detection sequence

1. `hostname` — confirm you're ON the machine (K11-ALPHA). If you can run commands, the box
   is up *now*; the question is what happened *earlier*.
2. `uptime` — a very low uptime right as you start (e.g. "up 13 min") is the smoking gun that
   it just rebooted.
3. `journalctl --list-boots` — compare the PREVIOUS boot's LAST entry timestamp to the CURRENT
   boot's FIRST entry. A multi-hour gap with zero entries = frozen/dead that whole time, not a
   clean shutdown. (Observed: previous boot last log 03:47, reboot 22:59 = ~19h of nothing.)
4. `last -x reboot shutdown` — a `reboot` entry with NO preceding `shutdown system down` entry =
   hard power-cycle (no clean `reboot`/`shutdown` command ran). The last clean shutdown may be
   weeks back.
5. Confirm it was a SILENT freeze: `sudo journalctl -b -1 | grep -iE "out of memory|oom-kill|panic|soft lockup|hard lockup|hung_task"`
   — if EMPTY, no OOM-kill and no kernel panic were logged. The kernel wedged (CPU/IO saturation
   or swap-thrash) so hard systemd couldn't even write a log line.
6. `sudo journalctl -b -1 -n 40` — see what was mid-flight at the freeze (typically a pile of
   concurrent heavy work: ollama inference, scraper swarm, crash-looping services) with the log
   just stopping mid-operation.

## Crash-loop smoking guns

`systemctl show <unit> -p NRestarts` — restart counters in the hundreds of thousands are
services crash-looping nonstop and churning resources:

- waydroid-session: 220,542 restarts (Android emulator — junk on a headless infra box)
- hermes-gateway-oliabo-lead: 16,720 restarts

A service whose `NRestarts` climbs into the thousands is a bug, not a transient.

## Pitfalls

- `last -x` (wtmp) and `journalctl --list-boots` DISAGREE — wtmp only records clean
  `reboot`/`shutdown` commands; journald records actual kernel boots. A hard power-cycle shows
  in journald but not wtmp. Trust journald for "when did it actually die."
- A kernel version bump between boots (e.g. 6.8.0-124 → 6.8.0-137) can just mean an apt upgrade
  landed on top of the freeze recovery — don't over-read it as the cause.
- After a hard-freeze recovery, the box re-runs ALL startup load at once (gateway restart wave,
  enrichment catch-up, Postgres UPDATE storm). Load 30+ on 16 cores within 20 min of reboot is
  NORMAL for this fleet — not proof of a new problem. Distinguish a RUNAWAY single process (one
  PID at 500%+ CPU) from a broad catch-up wave before acting.

## The Aug 18, 2026 freeze — timeline

- 03:47:18 AM — last log of the old boot, mid-swing (ollama inference at 1.5–2 t/s, MSV
  scrapers, obituary fetchers, waydroid + oliabo-lead crash-looping).
- No OOM-kill, no panic, no watchdog trigger — silent wedge.
- ~19h dead, then hard power-cycle at 22:59:41 (new kernel 6.8.0-137, no clean shutdown entry).
- 20 min later: load 31/16 cores, ollama llama-server 595% CPU, Postgres UPDATE storm, waydroid
  still crash-looping (53 restarts since reboot).

Root cause pattern: a 16-core box chronically oversubscribed (ollama + scraper swarm + ~20
gateways + crash-loop churn) wedges the kernel with no clean OOM/panic signature.
