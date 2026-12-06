#!/usr/bin/env python3
"""
PURPOSE:
    The cron-publisher sweeper: every 10 minutes, read the execution
    records of the three cron SYSTEMS on this box and file one
    clerk_checkins pulse per job/unit that ran, in the scraper's shape
    (source + message + metrics), so Lyra sees every cron fleet's runs
    and — under her expected-publisher rule — its silences.

WHY THIS SHAPE (design decisions, Spencer 2026-12-06, under Brian's
2026-10-26 ruling "all boxes/jobs/workers report in to Lyra" and his
2026-12-06 GO on routing cron publishers to her table):
    * One choke point per system instead of editing hundreds of job
      definitions: Hermes writes every run to each profile's
      cron/executions.db; OpenClaw writes every run to cron_run_logs
      in ~/.openclaw/state/openclaw.sqlite (the post-2026-10-14 home —
      the file store is migrated and dead); systemd knows every timer
      unit's last InvocationID/Result. Reading those records covers
      every run without touching what any job DOES.
    * Aggregation: one pulse per job per sweep (runs/failed/last
      status/max duration in metrics), not one per run — the per-run
      flood (e.g. a */2 job = 720 rows/day) would drown the table Lyra
      reads. Sources are per system+owner: hermes-cron:<profile>,
      openclaw-cron:<agent_id> (one store, several agents — main,
      dealsdesk, life-coach; cron errors are Lyra's beat for all of
      them per Brian's 2026-12-06 division of watch), systemd-timers,
      cron:<slug> (cron_wrap.sh covers system-cron entries separately).
    * Systemd vendor units (apt, logrotate, fstrim, fwupd, man-db,
      dpkg, motd, tmpfiles, e2scrub, apport, anacron, snap) are NOT
      SBOS's to report on and are excluded by denylist; every other
      timer unit on this box is Brian's machinery.
    * Watermarks live in ~/.hermes/cron_pulse_sweeper_state.json and
      advance only for sections that completed cleanly. First run
      backfills only 15 minutes (no historical flood). Systemd units
      are baselined silently on first sight (no pulse for runs that
      predate the sweeper).
    * The sweeper files one self-pulse per run (source
      cron-pulse-sweeper) so its own silence is visible to Lyra too.

    CRON_PULSE_DRY=1 prints what would be filed, files nothing, and
    does not advance state.
"""
import json
import os
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sbos_common  # noqa: E402

DRY = os.environ.get("CRON_PULSE_DRY") == "1"
STATE_PATH = Path.home() / ".hermes" / "cron_pulse_sweeper_state.json"
HERMES_PROFILES = Path.home() / ".hermes" / "profiles"
OPENCLAW_DB = Path.home() / ".openclaw" / "state" / "openclaw.sqlite"
FIRST_RUN_LOOKBACK_S = 15 * 60

VENDOR_UNITS = {
    "apt-daily.service", "apt-daily-upgrade.service", "logrotate.service",
    "fstrim.service", "fwupd-refresh.service", "man-db.service",
    "dpkg-db-backup.service", "motd-news.service",
    "update-notifier-download.service", "update-notifier-motd.service",
    "systemd-tmpfiles-clean.service", "e2scrub_all.service",
    "apport-autoreport.service", "anacron.service",
    "snap.firmware-updater.firmware-notifier.service",
    "launchpadlib-cache-clean.service",
}


def pulse(source, message, metrics):
    if DRY:
        print(f"DRY pulse {source}: {message} {metrics}")
        return True
    return sbos_common.pulse(source, message, metrics)


def load_state():
    try:
        return json.loads(STATE_PATH.read_text())
    except Exception:
        return {}


def save_state(state):
    if DRY:
        return
    tmp = STATE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=1))
    tmp.replace(STATE_PATH)


def iso_parse(s):
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None


# ---------------------------------------------------------------- hermes
def hermes_section(state):
    """Pulse per-job aggregates for Hermes profiles with a live
    executions.db (written in the last 24h). Returns (pulses, runs)."""
    pulses = runs = 0
    hw = state.setdefault("hermes", {})
    now = time.time()
    for prof_dir in sorted(HERMES_PROFILES.iterdir()):
        db = prof_dir / "cron" / "executions.db"
        if not db.exists() or now - db.stat().st_mtime > 86400:
            continue
        profile = prof_dir.name
        key = profile
        wm = hw.get(key)
        # NOTE: finished_at strings carry local offsets (-06:00) while a
        # computed UTC watermark string would not compare correctly
        # against them in SQL — so rows are filtered in Python on parsed
        # datetimes. The table is capped (~1000 rows), so this is cheap.
        if wm is None:
            wm_dt = datetime.fromtimestamp(now - FIRST_RUN_LOOKBACK_S,
                                           tz=timezone.utc)
            wm_id = ""
        else:
            wm_dt = iso_parse(wm[0]) or datetime.fromtimestamp(
                now - FIRST_RUN_LOOKBACK_S, tz=timezone.utc)
            wm_id = wm[1]
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            fetched = con.execute(
                "SELECT id, job_id, status, started_at, finished_at, "
                "error FROM executions WHERE finished_at IS NOT NULL"
            ).fetchall()
        finally:
            con.close()
        rows = [r for r in fetched
                if (iso_parse(r[4]) or datetime.min.replace(
                    tzinfo=timezone.utc), r[0]) > (wm_dt, wm_id)]
        rows.sort(key=lambda r: (iso_parse(r[4]), r[0]))
        if not rows:
            hw[key] = [wm_dt.isoformat(), wm_id]
            continue
        names = {}
        try:
            data = json.loads((prof_dir / "cron" / "jobs.json").read_text())
            job_list = data["jobs"] if isinstance(data, dict) else data
            names = {j["id"]: j.get("name", j["id"]) for j in job_list}
        except Exception:
            pass
        agg = {}
        for _id, job_id, status, started, finished, error in rows:
            a = agg.setdefault(job_id, {"runs": 0, "failed": 0,
                                        "last_status": status,
                                        "max_duration_s": 0.0,
                                        "last_error": None})
            a["runs"] += 1
            if status != "completed":
                a["failed"] += 1
                if error:
                    a["last_error"] = str(error)[:300]
            a["last_status"] = status
            s, f = iso_parse(started), iso_parse(finished)
            if s and f:
                a["max_duration_s"] = max(a["max_duration_s"],
                                          (f - s).total_seconds())
            runs += 1
        for job_id, a in agg.items():
            name = names.get(job_id, job_id)
            msg = (f"hermes job '{name}': {a['runs']} run(s), "
                   f"{a['failed']} failed since last sweep")
            metrics = {"job_id": job_id, "job_name": name,
                       "runs": a["runs"], "failed": a["failed"],
                       "last_status": a["last_status"],
                       "max_duration_s": round(a["max_duration_s"], 2)}
            if a["last_error"]:
                metrics["last_error"] = a["last_error"]
            if pulse(f"hermes-cron:{profile}", msg, metrics):
                pulses += 1
        hw[key] = [rows[-1][4], rows[-1][0]]
    return pulses, runs


# -------------------------------------------------------------- openclaw
def openclaw_section(state):
    """Pulse per-job aggregates from OpenClaw's cron_run_logs (the
    post-migration cron store for ALL OpenClaw agents). Returns
    (pulses, runs)."""
    pulses = runs = 0
    ow = state.setdefault("openclaw", {})
    wm = ow.get("watermark_ms")
    if wm is None:
        wm = int((time.time() - FIRST_RUN_LOOKBACK_S) * 1000)
    if not OPENCLAW_DB.exists():
        return pulses, runs
    con = sqlite3.connect(f"file:{OPENCLAW_DB}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT l.job_id, l.status, l.duration_ms, l.error, l.ts, "
            "COALESCE(j.name, l.job_id), COALESCE(j.agent_id, 'unknown') "
            "FROM cron_run_logs l "
            "LEFT JOIN cron_jobs j ON j.store_key = l.store_key "
            "AND j.job_id = l.job_id WHERE l.ts > ? ORDER BY l.ts",
            (wm,)).fetchall()
        max_ts = con.execute(
            "SELECT COALESCE(MAX(ts), ?) FROM cron_run_logs",
            (wm,)).fetchone()[0]
    finally:
        con.close()
    # Group per (agent, job): all OpenClaw cron lives in ONE store, and
    # jobs belong to different agents (main / dealsdesk / life-coach).
    # Brian's 2026-12-06 division of watch: cron errors are LYRA's beat
    # for every agent — so sources are per agent_id, never folded into
    # one 'meghan' bucket (the first version's label was wrong: even
    # meghan-ceo-heartbeat runs under agent 'main').
    agg = {}
    for job_id, status, dur_ms, error, ts, name, agent_id in rows:
        a = agg.setdefault((agent_id, job_id),
                           {"name": name, "runs": 0, "failed": 0,
                            "last_status": status, "max_duration_ms": 0,
                            "last_error": None})
        a["runs"] += 1
        if status != "ok":
            a["failed"] += 1
            if error:
                a["last_error"] = str(error)[:300]
        a["last_status"] = status
        if dur_ms:
            a["max_duration_ms"] = max(a["max_duration_ms"], dur_ms)
        runs += 1
    for (agent_id, job_id), a in agg.items():
        msg = (f"openclaw job '{a['name']}': {a['runs']} run(s), "
               f"{a['failed']} failed since last sweep")
        metrics = {"job_id": job_id, "job_name": a["name"],
                   "agent_id": agent_id,
                   "runs": a["runs"], "failed": a["failed"],
                   "last_status": a["last_status"],
                   "max_duration_ms": a["max_duration_ms"]}
        if a["last_error"]:
            metrics["last_error"] = a["last_error"]
        if pulse(f"openclaw-cron:{agent_id}", msg, metrics):
            pulses += 1
    ow["watermark_ms"] = max_ts
    return pulses, runs


# --------------------------------------------------------------- systemd
def timer_units(user):
    cmd = ["systemctl"] + (["--user"] if user else []) + \
          ["list-timers", "--all", "--no-legend", "--no-pager"]
    env = dict(os.environ)
    env["XDG_RUNTIME_DIR"] = f"/run/user/{os.getuid()}"
    try:
        out = subprocess.run(cmd, capture_output=True, text=True,
                             timeout=30, env=env).stdout
    except Exception:
        return []
    units = []
    for line in out.splitlines():
        parts = line.split()
        if parts and parts[-1].endswith(".service"):
            units.append(parts[-1])
    return units


def systemd_section(state):
    """Pulse once per SBOS timer unit whose InvocationID changed since
    the last sweep (i.e. it ran). Returns (pulses, changes)."""
    pulses = changes = 0
    sw = state.setdefault("systemd", {})
    env = dict(os.environ)
    env["XDG_RUNTIME_DIR"] = f"/run/user/{os.getuid()}"
    for user in (False, True):
        scope = "user" if user else "system"
        for unit in timer_units(user):
            if unit in VENDOR_UNITS:
                continue
            cmd = ["systemctl"] + (["--user"] if user else []) + \
                  ["show", unit, "-p", "InvocationID", "-p", "Result",
                   "-p", "ExecMainStatus", "--no-pager"]
            try:
                out = subprocess.run(cmd, capture_output=True, text=True,
                                     timeout=15, env=env).stdout
            except Exception:
                continue
            props = dict(l.split("=", 1) for l in out.splitlines()
                         if "=" in l)
            inv = props.get("InvocationID", "")
            if not inv:
                continue
            k = f"{scope}:{unit}"
            prev = sw.get(k)
            sw[k] = inv
            if prev is None or prev == inv:
                continue
            changes += 1
            result = props.get("Result", "?")
            status = props.get("ExecMainStatus", "?")
            msg = (f"timer unit {unit} ({scope}) ran: "
                   f"result={result} exit={status}")
            if pulse("systemd-timers", msg,
                     {"unit": unit, "scope": scope, "result": result,
                      "exec_main_status": status}):
                pulses += 1
    return pulses, changes


def main():
    state = load_state()
    totals = {"errors": []}
    for name, fn in (("hermes", hermes_section),
                     ("openclaw", openclaw_section),
                     ("systemd", systemd_section)):
        try:
            p, r = fn(state)
            totals[f"{name}_pulses"] = p
            totals[f"{name}_runs"] = r
        except Exception as e:  # one bad section must not block others
            totals[f"{name}_pulses"] = 0
            totals[f"{name}_runs"] = 0
            totals["errors"].append(f"{name}: {e}")
            print(f"SECTION ERROR {name}: {e}", file=sys.stderr)
    save_state(state)
    msg = (f"swept cron publishers: hermes {totals['hermes_pulses']} rows "
           f"from {totals['hermes_runs']} runs; openclaw "
           f"{totals['openclaw_pulses']} rows from "
           f"{totals['openclaw_runs']} runs; systemd "
           f"{totals['systemd_pulses']} unit rows")
    if totals["errors"]:
        msg += "; ERRORS: " + "; ".join(totals["errors"])
    print(msg)
    if not DRY:
        sbos_common.pulse("cron-pulse-sweeper", msg,
                          {k: v for k, v in totals.items()
                           if k != "errors"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
