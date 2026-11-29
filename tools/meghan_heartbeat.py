#!/usr/bin/env python3
"""Meghan's decider heartbeat — OpenClaw Meghan CEO, on alpha.

Brian, 2026-11-08: Meghan (the OpenClaw CEO on k11 alpha — not
the InstantlyClaw rental, not Meghan Gamma) runs a half-hour
heartbeat on a 15-minute offset from Altair: Altair :05/:35,
Meghan :20/:50. Together they form the decider loop: the clerk
passes up reasoning-grade packages; either seat may break a
package into REAP/Sonic/Morpheus/Penny queue tasks; when all
tasks complete, BOTH seats review independently and vote, and
a package is decided only on dual agreement at 98% certainty.

This script is Meghan's decider-loop seat only — her wider CEO
duties live in her own profile machinery. Her reasoning runs as
queued Morpheus chat jobs (decider_lib SEAT_ENGINE), executed
by engine_runner; this script is the deterministic driver.
"""
import sys

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import decider_lib  # noqa: E402


def main():
    dry = "--dry-run" in sys.argv
    decider_lib.decider_step("meghan", dry_run=dry)
    print("meghan decider heartbeat: step complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
