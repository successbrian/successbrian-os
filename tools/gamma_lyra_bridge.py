#!/usr/bin/env python3
"""Gamma -> Lyra bridge (Brian's ruling, 2026-11-12: "Plug Gamma
into Lyra's watch too").

Lyra's watchdog reads successbrian_os.worker_heartbeats and flags
any worker whose heartbeat is older than 2 hours — but gamma
never wrote there; its pulse lands in successbrian_os.logs, which
only Spencer's watch read. This bridge is the adapter, and it
lives on ALPHA (gamma itself changes nothing):

- Read gamma's newest real log row (source_agent='gamma',
  excluding the alpha-written gamma_ping_rollup rows).
- Upsert worker_heartbeats worker_name='gamma' with
  last_heartbeat = gamma's TRUE last-pulse time (not now — the
  row must age honestly when gamma goes dark), last_status 'ok'
  when the pulse is under 15 minutes old, else 'dark', and an
  output note with the pulse time.

Run every 10 minutes (Lyra's own rhythm). Prints one line.
"""
import sys

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
from sbos_common import connect, pg_one  # noqa: E402


def main():
    last_pulse = pg_one(
        "SELECT max(created_at) FROM successbrian_os.logs "
        "WHERE source_agent = 'gamma' AND component <> 'gamma_ping_rollup'")
    if not last_pulse:
        print("Lyra bridge: no gamma pulse found in logs; nothing written.")
        return
    fresh = pg_one(
        "SELECT (%s > now() - interval '15 minutes')", (last_pulse,))
    status = "ok" if fresh else "dark"
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO successbrian_os.worker_heartbeats
            (worker_name, last_heartbeat, last_status, last_error,
             last_run_output)
        VALUES ('gamma', %s, %s, NULL, %s)
        ON CONFLICT (worker_name) DO UPDATE SET
            last_heartbeat = EXCLUDED.last_heartbeat,
            last_status = EXCLUDED.last_status,
            last_error = NULL,
            last_run_output = EXCLUDED.last_run_output
        """,
        (last_pulse, status,
         f"gamma pulse via logs bridge; last gamma log at {last_pulse}"))
    conn.commit()
    conn.close()
    print(f"Lyra bridge: gamma heartbeat written (status {status}, "
          f"last pulse {last_pulse}).")


if __name__ == "__main__":
    main()
