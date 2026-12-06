#!/usr/bin/env python3
"""
PURPOSE:
    Altair's half-hour check-in to Lyra (successbrian_os.clerk_checkins,
    source 'altair-heartbeat') — restored 2026-12-06 WITHOUT the v4pro
    machinery.

HISTORY:
    The pulse used to be filed at the end of tools/altair_heartbeat_v4pro.py,
    run from system cron at :05/:35. Those crontab lines were commented
    out ("KILLED 2026-12-01") and the script itself was later deleted
    under Brian's 2026-12-05 ruling deleting the v4pro workers — so the
    check-in died as a side effect, and Lyra flagged altair-heartbeat
    silent since 2026-12-01 01:35 CST. Brian's rulings kill v4pro, not
    the check-in: his 2026-10-26 ruling (all workers report in to Lyra)
    still stands, so the check-in is restored here as its own minimal
    publisher carrying only metrics this script can honestly measure:
    whether Altair's gateway process is alive and how fresh the cron
    ticker's last success is. The old v4pro-internal metrics
    (queued_handoffs / sonic_decomposed) are NOT reproduced — that
    machinery no longer exists and inventing them would be fiction.

    Runs from system cron at :05/:35 with the same quiet-window shape
    as the killed lines (Mon-Fri paused 02:00-05:00, Brian 2026-10-21).
"""
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sbos_common  # noqa: E402

TICKER_LAST_SUCCESS = Path(
    "/home/successbrian/.hermes/profiles/altair/cron/ticker_last_success")


def gateway_alive() -> bool:
    try:
        out = subprocess.run(
            ["pgrep", "-fc", "hermes_cli.main gateway run"],
            capture_output=True, text=True, timeout=10)
        return int((out.stdout or "0").strip() or 0) > 0
    except Exception:
        return False


def ticker_age_s():
    try:
        ts = float(TICKER_LAST_SUCCESS.read_text().strip())
        return max(0, int(time.time() - ts))
    except Exception:
        return None


def main() -> int:
    alive = gateway_alive()
    age = ticker_age_s()
    metrics = {"gateway_alive": alive, "ticker_age_s": age,
               "via": "altair_heartbeat_pulse"}
    if alive:
        message = "hi lyra, altair heartbeat checking in. see ya next tick"
    else:
        message = ("hi lyra, altair heartbeat checking in — WARNING: "
                   "altair gateway process not found")
    ok = sbos_common.pulse("altair-heartbeat", message, metrics)
    print(f"pulse {'filed' if ok else 'FAILED'}: {metrics}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
