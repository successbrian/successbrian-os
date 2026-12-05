#!/usr/bin/env python3
"""Lyra governor — the coded logic loop (Brian 2026-10-17).

SENSE → DECIDE → ACT → OBSERVE, every heartbeat tick. Deterministic.
Sonic is the only mode (the V4 Pro lane was removed 2026-12-05).
The machine never idles; it degrades gracefully.
"""
import json
import os
import subprocess
import urllib.request

PSQL = ["psql", "-h", "localhost", "-U", "postgres", "-d", "ecosystem_central",
        "-v", "ON_ERROR_STOP=1", "-t", "-A", "-F", "\t"]
ENV = {"PATH": "/usr/bin:/bin", "HOME": os.path.expanduser("~")}
SONIC_URL = "http://127.0.0.1:11439/v1/chat/completions"


def q(sql):
    r = subprocess.run(PSQL + ["-c", sql], capture_output=True, text=True,
                       timeout=30, env=ENV)
    return r.stdout.strip() if r.returncode == 0 else ""


def sense():
    """Read the machine's vital signs. Returns a dict."""
    s = {}
    # Escalation backlog (Brian's inbox pressure)
    s["brian_open"] = int(q("SELECT count(*) FROM successbrian_os.worker_escalations "
                            "WHERE tier = 'brian' AND status = 'open';") or 0)
    # Recent errors
    s["errors_1h"] = int(q("SELECT count(*) FROM successbrian_os.chain_controls "
                           "WHERE key LIKE 'lyra_err_%' "
                           "AND updated_at > now() - interval '1 hour';") or 0)
    # Current mode
    s["mode"] = q("SELECT value FROM successbrian_os.chain_controls "
                  "WHERE key = 'lyra_mode';").strip() or "sonic"
    s["halted"] = q("SELECT value FROM successbrian_os.chain_controls "
                    "WHERE key = 'lyra_chain_halted';").strip() == "true"
    return s


def decide(s):
    """Deterministic policy. Returns (mode, actions, reasons)."""
    actions, reasons = [], []
    if s["halted"]:
        return "halted", [], ["kill-switch engaged — no action"]
    # Model routing: Sonic is the only mode (V4 Pro lane removed
    # 2026-12-05). Pin the stored mode to sonic if it says otherwise.
    if s["mode"] != "sonic":
        actions.append(("mode", "sonic"))
        reasons.append("mode was '%s' -- pinned to sonic (only mode)"
                       % s["mode"])
    mode = "sonic"
    # Backpressure: inbox flooding
    if s["brian_open"] >= 5:
        actions.append(("slow_brian_tier", True))
        reasons.append("%d open Brian escalations — new brian-tier filings pause "
                       "until he catches up" % s["brian_open"])
    # Error watch
    if s["errors_1h"] >= 3:
        reasons.append("%d worker errors in the last hour — approaching "
                       "auto-halt threshold" % s["errors_1h"])
    return mode, actions, reasons


def act(mode, actions, dry_run=False):
    """Apply decisions. Writes to chain_controls."""
    for key, val in actions:
        if key == "mode":
            if not dry_run:
                q("UPDATE successbrian_os.chain_controls SET value = '%s', "
                  "updated_at = now() WHERE key = 'lyra_mode';" % val)
            print("governor: mode -> %s" % val)
        elif key == "slow_brian_tier":
            if not dry_run:
                q("UPDATE successbrian_os.chain_controls SET value = 'true', "
                  "updated_at = now() WHERE key = 'lyra_slow_brian_tier';")
            print("governor: brian-tier filing slowed")


def observe(s, mode, actions, reasons, dry_run=False):
    """Log the loop's sense/decide/act for audit."""
    entry = {"mode": mode,
             "actions": [a[0] + "=" + str(a[1]) for a in actions],
             "reasons": reasons,
             "sense": {"brian_open": s.get("brian_open"),
                       "errors_1h": s.get("errors_1h")}}
    if not dry_run:
        q("INSERT INTO successbrian_os.governor_log (entry) VALUES ('%s');"
          % json.dumps(entry).replace("'", "''"))
    return entry


def main(dry_run=False):
    # Ensure control keys + log table exist
    q("CREATE TABLE IF NOT EXISTS successbrian_os.governor_log "
      "(id SERIAL PRIMARY KEY, at TIMESTAMPTZ DEFAULT now(), entry JSONB);")
    q("INSERT INTO successbrian_os.chain_controls (key, value) "
      "VALUES ('lyra_mode', 'sonic'), ('lyra_slow_brian_tier', 'false') "
      "ON CONFLICT (key) DO NOTHING;")
    s = sense()
    mode, actions, reasons = decide(s)
    act(mode, actions, dry_run)
    entry = observe(s, mode, actions, reasons, dry_run)
    print("governor: mode=%s brian_open=%d" % (mode, s.get("brian_open")))
    for r in reasons:
        print("  -", r)
    return entry


if __name__ == "__main__":
    import sys
    main(dry_run="--dry-run" in sys.argv)
