#!/usr/bin/env python3
"""Agent wake — the SBOS heartbeat cron wakes the agent profile.

Brian, 2026-11-08: the Altair/Meghan heartbeats are SBOS crons
that wake the agent EVERY heartbeat to analyze and do work,
and can also fire workers when only a worker is needed (the
worker lane is the engine queues + the heartbeat scripts'
deterministic steps; this script is the wake lane).

Mechanics: hermes -p <seat> -z <packet prompt> — a one-shot
agent run on the profile's own model (Altair: local Sonic
qwen-a3b; Meghan: her profile's configured provider). The
packet comes from wake_lib (decider state of play). Output is
appended to ~/logs/<seat>-wake.log with the run's exit status;
a failed or timed-out wake is logged, never silent. The run is
capped at 20 minutes so a stuck agent cannot wedge the
half-hour cadence.

usage: agent_wake.py <altair|meghan>
"""
import subprocess
import sys
from datetime import datetime

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import wake_lib  # noqa: E402

HERMES = "/home/successbrian/.hermes/hermes-agent/venv/bin/hermes"
TIMEOUT_S = 1200


def main():
    seat = sys.argv[1] if len(sys.argv) > 1 else "altair"
    if seat not in ("altair", "meghan"):
        print("unknown seat: %s" % seat)
        return 2
    prompt = wake_lib.wake_prompt(seat)
    stamp = datetime.now().isoformat(timespec="seconds")
    print("=== wake %s at %s ===" % (seat, stamp), flush=True)
    try:
        p = subprocess.run(
            [HERMES, "-p", seat, "-z", prompt],
            capture_output=True, text=True, timeout=TIMEOUT_S)
        out = (p.stdout or "").strip()
        err = (p.stderr or "").strip()
        print(out[-8000:] if out else "(no stdout)")
        if err:
            print("[stderr] " + err[-1500:])
        print("=== wake %s exit %d ===" % (seat, p.returncode),
              flush=True)
        return 0 if p.returncode == 0 else 1
    except subprocess.TimeoutExpired:
        print("=== wake %s TIMED OUT after %ds ===" % (seat, TIMEOUT_S),
              flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
