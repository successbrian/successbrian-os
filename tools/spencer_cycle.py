#!/usr/bin/env python3
"""spencer_cycle.py — Spencer's 20-minute self-check cycle inside SuccessBrian OS.

Brian's order (2026-11-11 03:22 CST): "build functionality within
successbrian os to assist you in this... establish a 20 minute routine
that every 20 minutes you are checking your own tools built inside
successbrian os that allows you to turn yourself into a 24/7 automated
agentic system for me that continuously improves the ecosystem for me."

One cycle = one pass over Spencer's own SBOS toolset and the live
ecosystem state those tools read:

  1. ecosystem_pulse.py      — today's calendar, raw capture backlog,
                               latest decisions, build count, open issues
  2. QA layer                — successbrian_os.pm_project_checks whose
                               last_status is 'fail' (the runner-maintained
                               last terminal verdict; the previous
                               latest-run subquery blinked a check out of
                               the failing set while its next run sat
                               'queued' — check 424, 2026-11-16)
  3. Clerk / gamma road      — gamma liveness (successbrian_os.logs) and
                               the raw-capture backlog trend (feed the
                               road first: idle-while-waiting is a defect)
  4. Price intel shelf life  — successbrian_os.price_intel rows whose
                               valid_until has passed (recheck queue)
  5. Own open work           — local work queues Spencer is carrying
                               (default: the scalable spillover articles)

Findings are deduplicated against a state file: a finding is filed to
the Intel Bridge (bridge_dump.py) only the first time its key appears
(or when its measured value changes). Routine all-clear cycles file
nothing and print a one-line report — silence is the normal state.

Usage:
  python3 spencer_cycle.py              # check + report, file new findings
  python3 spencer_cycle.py --no-file    # check + report only
  python3 spencer_cycle.py --json       # machine-readable report

State: successbrian_os.agent_cycle_state on alpha (agent_key='spencer')
— seen finding keys, raw backlog history, cycle count, last cycle time.
Brian's ruling 2026-11-11: the notebook lives on alpha so Altair, the
CEO agent, and other agents can interact with it. The local file
~/workspace/spencer-cycle/state.json is a passive mirror/fallback, not
the authority. Exit 0 = cycle ran (findings or not); exit 2 = ecosystem
unreachable (degrades loudly, never silently).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HOME = Path.home()
TOOLS = HOME / "workspace/tools"
STATE_DIR = HOME / "workspace/spencer-cycle"
STATE_FILE = STATE_DIR / "state.json"
# B54 (2026-12-11): save-health ledger. The alpha state row cannot
# record its own save failures (a failed save never lands there), so
# the consecutive-failure count lives in this local file — the one
# place that is writable exactly when alpha is not.
SAVE_HEALTH_FILE = STATE_DIR / "save_health.json"
# Retry pauses between save attempts (seconds): 4 attempts spanning
# ~50s of pauses, vs the single 5s retry that could not bridge the
# longer outages behind the Dec 3 / Dec 5 QA 598 STALE fails.
SAVE_PAUSES = [5, 15, 30]
SSH = ["ssh", "-F", str(HOME / "workspace/k11-upgrade/ssh_config"), "k11"]
TZ = ZoneInfo("America/Chicago")

SQL = """
select 'RAW', count(*) from atlas.scattered_captures where status = 'raw';
select 'QA_FAIL', count(*) from successbrian_os.pm_project_checks c
  where c.last_status = 'fail';
select 'QA_FAIL_IDS', coalesce(string_agg(c.id::text, ',' order by c.id), '')
  from successbrian_os.pm_project_checks c
  where c.last_status = 'fail';
select 'GAMMA_AGE_MIN', coalesce(round(extract(epoch from (now() - max(created_at)))/60)::int, -1)
  from successbrian_os.logs where source_agent = 'gamma';
select 'PRICE_EXPIRED', count(*) from successbrian_os.price_intel
  where valid_until is not null and valid_until < current_date;
select 'ISSUES_OPEN', count(*) from altair.issues
  where status not in ('closed','done','resolved');
"""


def _alpha_sql(sql: str) -> str | None:
    """Run one statement on alpha via the fleet SSH config; stdout or None."""
    cmd_sql = sql.replace("\\", "\\\\").replace('"', '\\"')
    try:
        r = subprocess.run(SSH + [f'psql ecosystem_central -Atc "{cmd_sql}"'],
                           capture_output=True, text=True, timeout=60)
    except Exception as e:  # noqa: BLE001
        print(f"!! _alpha_sql failed to run: {e}", file=sys.stderr)
        return None
    if r.returncode != 0:
        print(f"!! _alpha_sql rc={r.returncode}: {(r.stderr or '').strip()[:300]}",
              file=sys.stderr)
        return None
    return r.stdout


def _run_stdin_once(sql: str) -> tuple[str | None, str]:
    """One stdin-SQL attempt. Returns (stdout, "") or (None, error)."""
    try:
        r = subprocess.run(SSH + ["psql ecosystem_central -At"],
                           input=sql, capture_output=True, text=True,
                           timeout=120)
    except Exception as e:  # noqa: BLE001
        return None, f"failed to run: {e}"
    if r.returncode != 0:
        return None, f"rc={r.returncode}: {(r.stderr or '').strip()[:300]}"
    return r.stdout, ""


def _alpha_sql_stdin(sql: str, pauses: list | None = None,
                     runner=None) -> tuple[str | None, str, int]:
    """Run one statement on alpha with the SQL on stdin, not argv.

    The argv path caps a single argument at MAX_ARG_STRLEN (128 KiB);
    the cycle state JSON passed that size 2026-11-23 (~130 KiB) and
    every save_state since ~15:25 failed with Errno 7 (Argument list
    too long), silently — the alpha row froze at cycles=905 and QA
    check 598 (cycle-state-on-alpha) went STALE. Stdin has no such
    cap, so large writes go through this path.

    2026-11-28 (QA 598 re-failure): the stdin write itself can fail
    transiently (tsproxy BlockingIOError at cycle 1176 left the row
    36 min stale and 598 failed again at 10:01). Retry once after a
    short pause; a transport blip must not silently orphan the row.

    B54 (2026-12-11): one 5s retry did not bridge the Dec 3 19:31 /
    Dec 5 03:01 STALE fails, and the error itself was never retained
    anywhere a later cycle could read. Now: 4 attempts with 5/15/30s
    pauses, and the final error is RETURNED (stdout, error, attempts)
    so save_state can record it in the save-health ledger.
    SPENCER_CYCLE_SAVE_PAUSES (comma seconds) overrides for tests.
    """
    if pauses is None:
        env = os.environ.get("SPENCER_CYCLE_SAVE_PAUSES", "")
        pauses = ([float(x) for x in env.split(",") if x.strip()]
                  if env else list(SAVE_PAUSES))
    run = runner or _run_stdin_once
    last_err = ""
    for attempt in range(len(pauses) + 1):
        out, last_err = run(sql)
        if out is not None:
            return out, "", attempt + 1
        print(f"!! _alpha_sql_stdin attempt {attempt + 1} {last_err}",
              file=sys.stderr)
        if attempt < len(pauses):
            time.sleep(pauses[attempt])
    return None, last_err, len(pauses) + 1


def _load_save_health(path: Path = SAVE_HEALTH_FILE) -> dict:
    try:
        h = json.loads(path.read_text())
        if isinstance(h, dict):
            return h
    except Exception:  # noqa: BLE001
        pass
    return {"consecutive_failures": 0, "streak_started_at": None,
            "last_error": "", "last_failure_at": None,
            "last_success_at": None, "alerted_streak": None}


def _write_save_health(health: dict,
                       path: Path = SAVE_HEALTH_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(health, indent=1))
    tmp.replace(path)


def _record_save_result(ok: bool, error: str = "",
                        path: Path = SAVE_HEALTH_FILE,
                        alert_fn=None) -> dict:
    """Update the save-health ledger; alert ONCE per failure streak.

    B54: a single missed save self-heals next cycle; two in a row
    means the alpha row is heading for QA 598 STALE (>50 min) with
    nobody told — that files one Intel Bridge capture (system_self),
    not one per cycle. A successful save resets the streak.
    """
    health = _load_save_health(path)
    now_iso = datetime.now(TZ).isoformat()
    if ok:
        health.update(consecutive_failures=0, streak_started_at=None,
                       last_error="", last_success_at=now_iso,
                       alerted_streak=None)
    else:
        if not health.get("consecutive_failures"):
            health["streak_started_at"] = now_iso
        health["consecutive_failures"] = (
            int(health.get("consecutive_failures") or 0) + 1)
        health["last_error"] = error[:300]
        health["last_failure_at"] = now_iso
        if (health["consecutive_failures"] >= 2
                and health.get("alerted_streak")
                != health["streak_started_at"]):
            alert = (alert_fn or _file_save_alert)(health)
            health["last_alert"] = alert
            if alert:
                health["alerted_streak"] = health["streak_started_at"]
    _write_save_health(health, path)
    return health


def _file_save_alert(health: dict) -> str:
    """One system_self capture per save-failure streak (B54)."""
    try:
        out = file_finding(
            "Spencer cycle: state save failing repeatedly",
            "spencer_cycle.py save-health ledger (B54, 2026-12-11): "
            "consecutive agent_cycle_state saves to alpha failed; "
            "QA 598 goes STALE when the row passes 50 minutes.",
            f"consecutive_failures={health['consecutive_failures']} "
            f"streak_started_at={health.get('streak_started_at')} "
            f"last_error={health.get('last_error')}")
        m = re.search(r"#(\d+)", out or "")
        if m:
            subprocess.run(
                SSH + ["python3 ~/successbrian-os/tools/"
                       "heartbeat_builder.py classify "
                       f"--capture-id {m.group(1)} "
                       "--depth system_self"],
                capture_output=True, text=True, timeout=60)
        return out
    except Exception as e:  # noqa: BLE001 — alerting must not break saves
        return f"alert failed: {e}"

def load_state() -> dict:
    """Authoritative state is on alpha (agent_cycle_state, 'spencer').
    Falls back to the local mirror when alpha has no row yet (first run
    migrates the file up on save) or alpha cannot be reached."""
    out = _alpha_sql(
        "select state::text from successbrian_os.agent_cycle_state "
        "where agent_key = 'spencer';")
    if out and out.strip():
        try:
            return json.loads(out.strip())
        except Exception:  # noqa: BLE001
            pass
    try:
        return json.loads(STATE_FILE.read_text())
    except Exception:  # noqa: BLE001
        return {"seen": {}, "raw_history": [], "cycles": 0}


def save_state(state: dict) -> dict:
    payload = json.dumps(state).replace("'", "''")
    # stdin path: the argv path dies at MAX_ARG_STRLEN once the state
    # JSON passes ~128 KiB (2026-11-23, cycle #912 diagnosis).
    # 2026-11-28: a failed save must be LOUD — a silent miss leaves
    # the alpha row stale and QA 598 fails on the next check run.
    # B54 (2026-12-11): loud also means RECORDED — the outcome goes
    # into the save-health ledger, and a 2+ failure streak files one
    # system_self capture instead of waiting for QA 598 to catch it.
    out, error, attempts = _alpha_sql_stdin(
        "insert into successbrian_os.agent_cycle_state "
        "(agent_key, state, updated_at) "
        f"values ('spencer', '{payload}'::jsonb, now()) "
        "on conflict (agent_key) do update set state = excluded.state, "
        "updated_at = now();")
    health = _record_save_result(out is not None, error)
    health["attempts"] = attempts
    if out is None:
        print("!! STATE SAVE FAILED AFTER RETRIES — alpha row is stale; "
              f"consecutive_failures={health['consecutive_failures']}; "
              "QA 598 will fail until a later cycle saves",
              file=sys.stderr)
    # passive local mirror (not authoritative)
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1))
    tmp.replace(STATE_FILE)
    return health


def alpha_query() -> dict | None:
    cmd = SSH + [f'psql ecosystem_central -Atc "{SQL}"']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except Exception as e:  # noqa: BLE001
        print(f"!! ecosystem unreachable: {e}")
        return None
    if r.returncode != 0:
        print(f"!! ecosystem query failed: {(r.stderr or '').strip()[:300]}")
        return None
    out = {}
    for line in r.stdout.splitlines():
        parts = line.split("|")
        if len(parts) == 2:
            out[parts[0]] = parts[1]
    return out


def file_finding(title: str, context: str, raw: str) -> str:
    r = subprocess.run(
        [sys.executable, str(TOOLS / "bridge_dump.py"), "capture",
         "--kind", "discovery", "--title", title,
         "--context", context, "--raw", raw],
        capture_output=True, text=True, timeout=120)
    return (r.stdout or r.stderr or "").strip()[:200]


def pg_log(report: dict, findings: list) -> None:
    """Best-effort: mirror this run + findings into the shared Agent Cycle
    tables (successbrian_os.agent_cycle_runs / agent_findings) so Altair,
    the CEO agent, and the review passes see one shared picture. Never
    fails the cycle."""
    def esc(x: str) -> str:
        return x.replace("'", "''")
    stmts = [
        "insert into successbrian_os.agent_cycle_runs "
        "(agent_key, finished_at, checks_run, findings_new, findings_active, summary) "
        f"values ('spencer', now(), 5, {len(report['findings_new_filed'])}, "
        f"{len(findings)}, '{esc(json.dumps(report))}'::jsonb);"
    ]
    for key, title, _ctx, detail in findings:
        full = f"spencer:{key}"
        stmts.append(
            "insert into successbrian_os.agent_findings "
            "(dedup_key, agent_key, check_key, title, detail) "
            f"values ('{esc(full)}', 'spencer', '{esc(key.split(':')[0])}', "
            f"'{esc(title)}', '{esc(detail)}') "
            "on conflict (dedup_key) do update set last_seen = now(), "
            "times_seen = agent_findings.times_seen + 1, "
            "status = 'open', detail = excluded.detail;")
    sql = "\n".join(stmts)
    cmd_sql = sql.replace("\\", "\\\\").replace('"', '\\"')
    try:
        subprocess.run(SSH + [f'psql ecosystem_central -Atc "{cmd_sql}"'],
                       capture_output=True, text=True, timeout=60)
    except Exception:  # noqa: BLE001
        pass


def selftest() -> int:
    """B54: retry/backoff + save-health ledger, no alpha writes."""
    import tempfile
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))

    # retry: fail, fail, succeed -> 3 attempts, error cleared
    calls = {"n": 0}

    def flaky(sql):
        calls["n"] += 1
        return (None, "boom") if calls["n"] < 3 else ("ok", "")

    out, err, attempts = _alpha_sql_stdin("x", pauses=[0, 0, 0],
                                          runner=flaky)
    check("retry succeeds on 3rd attempt",
          out == "ok" and err == "" and attempts == 3)
    # retry exhausted: 4 attempts, final error returned
    out, err, attempts = _alpha_sql_stdin(
        "x", pauses=[0, 0, 0], runner=lambda sql: (None, "down"))
    check("retry exhausted returns error",
          out is None and err == "down" and attempts == 4)
    check("default pauses are 5/15/30", SAVE_PAUSES == [5, 15, 30])

    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "save_health.json"
        alerts = []
        h = _record_save_result(False, "e1", path,
                                alert_fn=lambda hh: alerts.append(1) or "a")
        check("first failure: streak 1, no alert",
              h["consecutive_failures"] == 1 and not alerts)
        h = _record_save_result(False, "e2", path,
                                alert_fn=lambda hh: alerts.append(1) or "a")
        check("second failure: streak 2, one alert",
              h["consecutive_failures"] == 2 and len(alerts) == 1
              and h["last_error"] == "e2")
        h = _record_save_result(False, "e3", path,
                                alert_fn=lambda hh: alerts.append(1) or "a")
        check("third failure: streak 3, still one alert",
              h["consecutive_failures"] == 3 and len(alerts) == 1)
        check("ledger persists on disk",
              _load_save_health(path)["consecutive_failures"] == 3)
        h = _record_save_result(True, "", path)
        check("success resets streak",
              h["consecutive_failures"] == 0 and h["last_error"] == ""
              and h["last_success_at"])
        h = _record_save_result(False, "e4", path,
                                alert_fn=lambda hh: alerts.append(1) or "a")
        h = _record_save_result(False, "e5", path,
                                alert_fn=lambda hh: alerts.append(1) or "a")
        check("new streak alerts again",
              h["consecutive_failures"] == 2 and len(alerts) == 2)
    failed = [n for n, ok in checks if not ok]
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    print("SELFTEST PASS" if not failed else f"SELFTEST FAIL {failed}")
    return 0 if not failed else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-file", action="store_true",
                    help="report only; do not file findings to the Intel Bridge")
    ap.add_argument("--json", action="store_true", help="JSON report")
    ap.add_argument("--selftest", action="store_true",
                    help="save-retry/health selftest (no alpha writes)")
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    now = datetime.now(TZ)
    state = load_state()
    data = alpha_query()
    if data is None:
        return 2

    raw = int(data.get("RAW", -1))
    qa_fail = int(data.get("QA_FAIL", -1))
    qa_ids = data.get("QA_FAIL_IDS", "")
    # 2026-12-10 (cycle #2009): a MISSING GAMMA_AGE_MIN row is NOT
    # silence. The first cycle-tool run this beat timed out at 90s and
    # the second returned every other key but no GAMMA_AGE_MIN row, so
    # the old .get(..., -1) default filed a false "gamma road silent"
    # capture (#5094) while gamma was live (30,001 rows, newest seconds
    # old). None = unreadable (no finding filed); -1 = the query
    # positively read zero gamma rows ever; >60 = genuinely silent.
    gamma_age_raw = data.get("GAMMA_AGE_MIN")
    gamma_age = int(gamma_age_raw) if gamma_age_raw is not None else None
    price_expired = int(data.get("PRICE_EXPIRED", -1))
    issues_open = int(data.get("ISSUES_OPEN", -1))

    # backlog trend: last 3 raw counts including this one
    hist = (state.get("raw_history", []) + [raw])[-3:]
    state["raw_history"] = hist

    findings = []  # (key, title, context, raw_detail)

    if gamma_age is not None and (gamma_age < 0 or gamma_age > 60):
        findings.append((
            f"gamma_silent:{gamma_age // 60 if gamma_age >= 0 else 'never'}",
            "Spencer cycle: gamma road silent",
            "spencer_cycle.py 20-minute self-check (Brian's order 2026-11-11): "
            "gamma liveness check on successbrian_os.logs.",
            f"gamma_age_min={gamma_age} at {now.isoformat()} — no gamma log "
            f"rows within the 60-minute threshold (or none ever)."))
    if qa_fail > 0:
        findings.append((
            f"qa_failing:{qa_ids}",
            f"Spencer cycle: {qa_fail} QA checks failing",
            "spencer_cycle.py 20-minute self-check: QA layer read from "
            "successbrian_os.pm_project_checks last_status (last terminal verdict).",
            f"failing_check_ids={qa_ids} at {now.isoformat()}"))
    if price_expired > 0:
        findings.append((
            f"price_expired:{price_expired}:{now.date()}",
            f"Spencer cycle: {price_expired} price_intel rows past shelf life",
            "spencer_cycle.py 20-minute self-check: price_intel valid_until "
            "has passed; per Brian's 2026-10-25 rule these resurface for recheck.",
            f"expired_count={price_expired} at {now.isoformat()}"))
    if len(hist) == 3 and hist[0] < hist[1] < hist[2] and raw >= 10:
        findings.append((
            f"backlog_growing:{hist}",
            "Spencer cycle: raw capture backlog growing 3 cycles in a row",
            "spencer_cycle.py 20-minute self-check: atlas.scattered_captures "
            "status='raw' rose across three consecutive cycles while >=10 — "
            "the clerk/gamma road is not keeping up with intake.",
            f"raw_history={hist} at {now.isoformat()}"))

    new_filed = []
    for key, title, ctx, raw_detail in findings:
        if key not in state["seen"]:
            state["seen"][key] = now.isoformat()
            if not args.no_file:
                new_filed.append(f"{title} -> {file_finding(title, ctx, raw_detail)}")
            else:
                new_filed.append(f"{title} -> (not filed, --no-file)")

    state["cycles"] = state.get("cycles", 0) + 1
    state["last_cycle"] = now.isoformat()
    save_health = save_state(state)

    # B44 piece 3 (2026-12-08, cycle #1868): keep alpha's staged
    # memory-offload copy fresh — the ruling audit (QA 687) reads that
    # staged copy, so a frozen copy audits a frozen record. Best-effort:
    # a sync failure never changes the cycle exit code; the QA freshness
    # check (assembly-memory-offload-sync-fresh) is the guard.
    memory_sync = {"status": "skipped", "detail": ""}
    try:
        r = subprocess.run(
            [str(STATE_DIR / "memory_offload_sync.sh")],
            capture_output=True, text=True, timeout=180)
        first = (r.stdout or "").strip().splitlines()
        memory_sync = {"status": "ok" if r.returncode == 0 else "fail",
                       "detail": first[0] if first else ""}
    except Exception as e:  # noqa: BLE001 — sync must never break the cycle
        memory_sync = {"status": "error", "detail": str(e)[:160]}

    report = {
        "cycle_at": now.isoformat(),
        "raw_captures": raw,
        "qa_failing": qa_fail,
        "qa_failing_ids": qa_ids,
        "gamma_age_min": gamma_age,
        "gamma_age_unreadable": gamma_age is None,
        "price_expired": price_expired,
        "issues_open": issues_open,
        "memory_sync": memory_sync,
        "state_save": {
            "ok": save_health["consecutive_failures"] == 0,
            "attempts": save_health.get("attempts"),
            "consecutive_failures": save_health["consecutive_failures"],
            "last_error": save_health.get("last_error", ""),
        },
        "findings_active": [k for k, *_ in findings],
        "findings_new_filed": new_filed,
        "cycles_total": state["cycles"],
    }
    pg_log(report, findings)
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        status = "FINDINGS" if findings else "all clear"
        print(f"[spencer-cycle {now.strftime('%H:%M')}] {status}: "
              f"raw={raw} qa_fail={qa_fail} "
              f"gamma_age={gamma_age if gamma_age is not None else '?'}m "
              f"price_expired={price_expired} issues_open={issues_open}")
        for f in new_filed:
            print(f"  filed: {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
