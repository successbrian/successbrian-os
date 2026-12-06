#!/usr/bin/env python3
"""
PURPOSE:
    File ONE row in Lyra's table (successbrian_os.clerk_checkins) from
    the command line: cron_pulse_once.py SOURCE MESSAGE [METRICS_JSON]

WHY:
    Brian's 2026-10-26 ruling: all boxes/jobs/workers report in to Lyra
    via clerk_checkins. sbos_common.pulse() is the write path, but shell
    wrappers (cron_wrap.sh) need a tiny CLI door into it instead of
    re-implementing the insert. Exit code is 0 when the row landed,
    1 when it did not — callers that must not fail (cron_wrap.sh) ignore it.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main(argv):
    # Root-run cron.d entries: Postgres peer auth has no 'root' role, so
    # a root caller re-executes this file as successbrian (the pulse is
    # one INSERT of caller-supplied strings; nothing else runs).
    if os.geteuid() == 0 and not os.environ.get("CRON_PULSE_AS_USER"):
        env = dict(os.environ, CRON_PULSE_AS_USER="1")
        p = subprocess.run(
            ["sudo", "-u", "successbrian", "/usr/bin/python3",
             str(Path(__file__).resolve())] + argv[1:],
            env=env, capture_output=True, text=True, timeout=60)
        return p.returncode
    import sbos_common  # noqa: E402
    if len(argv) < 3:
        print("usage: cron_pulse_once.py SOURCE MESSAGE [METRICS_JSON]",
              file=sys.stderr)
        return 2
    source, message = argv[1], argv[2]
    metrics = {}
    if len(argv) > 3:
        try:
            metrics = json.loads(argv[3])
        except Exception:
            metrics = {"raw_metrics": argv[3]}
    return 0 if sbos_common.pulse(source, message, metrics) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
