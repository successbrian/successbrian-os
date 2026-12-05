#!/usr/bin/env python3
"""snappy_core.py — the common Snappy Intake path for SuccessBrian OS.

Brian's commission (2026-12-05): Snappy Intake, coded into place, one
common path for every kept chat surface — Altair on TUI / RoadChat /
Telegram, Meghan on Telegram. A Brian message enters here once; this
module writes the ecosystem records, and the follow-up worker
(snappy_worker.py) plans, writes the delegation tasks, watches them,
assembles the result, and delivers it back to the owning agent.

What ingest does (fast, ~1s, no LLM call):
  1. one row in successbrian_os.snappy_intakes (the correlation record
     every surface, job, and delivery hangs off)
  2. goal + daily note via the proven intake helper
     (/home/agents/workspace/scripts/altair_intake.py, mode 'all')
  3. one PM task row in successbrian_os.tasks (the plan/follow-through
     record dispatchers and the worker share)

Delegation jobs written later (by the worker, or by Altair's in-session
planner on the Hermes surfaces) register against the intake in
successbrian_os.snappy_intake_jobs, with source_ref 'snappy:<intake_id>'
on the engine-queue rows themselves.

CLI:
  ingest   --surface S --agent A --session K --text "..." \
           [--owner worker|hermes-planner] [--id UUID] [--no-records]
  register --intake UUID --engine penny|morpheus|sonic|reap \
           --job N [--kind K] [--probe P]
  status   --id UUID
  deliveries --surface S --session K [--take]
  assemble --id UUID
"""

import argparse
import json
import subprocess
import sys
import uuid

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import sbos_common as S  # noqa: E402

INTAKE_HELPER = "/home/agents/workspace/scripts/altair_intake.py"

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.snappy_intakes (
    id uuid PRIMARY KEY,
    surface text NOT NULL,
    agent text NOT NULL,
    session_key text,
    owner text NOT NULL DEFAULT 'worker',
    raw_text text NOT NULL,
    status text NOT NULL DEFAULT 'new',
    goal_id bigint,
    pm_task_id bigint,
    delegation_id text,
    ack_text text,
    plan jsonb,
    result_text text,
    created_at timestamptz NOT NULL DEFAULT NOW(),
    updated_at timestamptz NOT NULL DEFAULT NOW(),
    ready_at timestamptz,
    delivered_at timestamptz
);
CREATE TABLE IF NOT EXISTS successbrian_os.snappy_intake_jobs (
    intake_id uuid NOT NULL,
    engine text NOT NULL,
    job_id bigint,
    kind text,
    probe_id text,
    created_at timestamptz NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS snappy_intakes_status_idx
    ON successbrian_os.snappy_intakes (status, created_at);
CREATE INDEX IF NOT EXISTS snappy_intake_jobs_intake_idx
    ON successbrian_os.snappy_intake_jobs (intake_id);
"""


def ensure_tables():
    S.pg_exec(DDL)


def _title(text):
    t = " ".join(str(text or "").split())
    return (t[:77] + "...") if len(t) > 80 else (t or "(empty intake)")


def _helper_all(title, text, agent):
    """Write goal + daily note through the proven intake helper.
    Returns the goal id (or None on any failure — intake never blocks
    on the record write)."""
    try:
        out = subprocess.run(
            ["python3", INTAKE_HELPER, "all",
             "--title", title, "--note", text,
             "--priority", "high", "--initiative", "15",
             "--worker", agent, "--json"],
            timeout=10, capture_output=True, text=True)
        data = json.loads(out.stdout or "{}")
        return data.get("goal_id")
    except Exception:
        return None


def _pm_task(agent, title, text, goal_id):
    return S.pg_one(
        "INSERT INTO successbrian_os.tasks "
        "(assigned_to, assigned_by, title, description, priority, "
        " status, goal_id, created_at) "
        "VALUES (%s, 'snappy-intake', %s, %s, 5, 'backlog', %s, NOW()) "
        "RETURNING id",
        (agent, title, text, goal_id))


def ack_for(surface, goal_id):
    g = f"goal #{goal_id}" if goal_id else "the intake record"
    return (f"Taken in. Logged as {g} with your note attached; the plan "
            f"and its tasks are running in the background now. "
            f"I will report back here when the work lands. "
            f"[ref:snappy-{surface}]")


def create_intake(surface, agent, session_key, text, owner="worker",
                  intake_id=None, write_records=True):
    ensure_tables()
    iid = intake_id or str(uuid.uuid4())
    title = _title(text)
    goal_id = pm_task_id = None
    if write_records:
        goal_id = _helper_all(title, text, agent)
        pm_task_id = _pm_task(agent, title, text, goal_id)
    ack = ack_for(surface, goal_id)
    status = "new" if owner == "worker" else "external"
    S.pg_exec(
        "INSERT INTO successbrian_os.snappy_intakes "
        "(id, surface, agent, session_key, owner, raw_text, status, "
        " goal_id, pm_task_id, ack_text) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
        "ON CONFLICT (id) DO NOTHING",
        (iid, surface, agent, session_key, owner, text, status,
         goal_id, pm_task_id, ack))
    return {"intake_id": iid, "goal_id": goal_id,
            "pm_task_id": pm_task_id, "ack": ack, "status": status}


def register_job(intake_id, engine, job_id, kind=None, probe_id=None):
    ensure_tables()
    S.pg_exec(
        "INSERT INTO successbrian_os.snappy_intake_jobs "
        "(intake_id, engine, job_id, kind, probe_id) "
        "VALUES (%s, %s, %s, %s, %s)",
        (intake_id, engine, job_id, kind, probe_id))
    return {"registered": True, "intake_id": intake_id,
            "engine": engine, "job_id": job_id}


def job_states(intake_id):
    """Live state of every job registered against an intake."""
    ensure_tables()
    links = S.pg_rows(
        "SELECT engine, job_id, kind, probe_id, created_at "
        "FROM successbrian_os.snappy_intake_jobs "
        "WHERE intake_id = %s ORDER BY created_at", (intake_id,))
    out = []
    for engine, job_id, kind, probe_id, created in links:
        state = {"engine": engine, "job_id": job_id, "kind": kind,
                 "probe_id": probe_id, "status": "unknown",
                 "result": None}
        if engine in ("penny", "morpheus", "sonic"):
            rows = S.pg_rows(
                f"SELECT status, result FROM successbrian_os.{engine}_queue "
                "WHERE id = %s", (job_id,))
            if rows:
                state["status"], state["result"] = rows[0]
        elif engine == "reap":
            rows = S.pg_rows(
                "SELECT status FROM bus.events WHERE id = %s", (job_id,))
            if rows:
                state["status"] = rows[0][0]
            if probe_id:
                verdicts = S.pg_rows(
                    "SELECT payload FROM bus.events "
                    "WHERE payload->>'probe_id' = %s AND id > %s "
                    "ORDER BY id DESC LIMIT 1", (probe_id, job_id))
                if verdicts:
                    payload = verdicts[0][0] or {}
                    state["status"] = "done"
                    state["result"] = (payload.get("verdict")
                                       or payload.get("result")
                                       or payload.get("text")
                                       or json.dumps(payload)[:800])
        out.append(state)
    return out


TERMINAL = {"done", "failed", "cancelled"}


def assemble(intake_id):
    row = S.pg_rows(
        "SELECT raw_text FROM successbrian_os.snappy_intakes "
        "WHERE id = %s", (intake_id,))
    ask = row[0][0] if row else ""
    lines = [f"Follow-up on your intake: {_title(ask)}"]
    for st in job_states(intake_id):
        label = st["kind"] or st["engine"]
        res = (st["result"] or "").strip()
        if len(res) > 600:
            res = res[:597] + "..."
        lines.append(f"- [{label}] {st['status']}"
                     + (f": {res}" if res else ""))
    return "\n".join(lines)


def pending_deliveries(surface, session_key, take=False):
    ensure_tables()
    rows = S.pg_rows(
        "SELECT id, result_text, created_at FROM "
        "successbrian_os.snappy_intakes "
        "WHERE surface = %s AND session_key = %s AND status = 'ready' "
        "ORDER BY created_at", (surface, session_key))
    out = [{"intake_id": str(r[0]), "result": r[1],
            "created_at": str(r[2])} for r in rows]
    if take:
        for d in out:
            S.pg_exec(
                "UPDATE successbrian_os.snappy_intakes "
                "SET status = 'delivered', delivered_at = NOW(), "
                "updated_at = NOW() WHERE id = %s", (d["intake_id"],))
    return out


def main():
    ap = argparse.ArgumentParser(description="Snappy Intake common core")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("ingest")
    p.add_argument("--surface", required=True)
    p.add_argument("--agent", required=True)
    p.add_argument("--session", default="")
    p.add_argument("--text", required=True)
    p.add_argument("--owner", default="worker")
    p.add_argument("--id", default=None)
    p.add_argument("--no-records", action="store_true")

    p = sub.add_parser("register")
    p.add_argument("--intake", required=True)
    p.add_argument("--engine", required=True)
    p.add_argument("--job", type=int, required=True)
    p.add_argument("--kind", default=None)
    p.add_argument("--probe", default=None)

    p = sub.add_parser("status")
    p.add_argument("--id", required=True)

    p = sub.add_parser("deliveries")
    p.add_argument("--surface", required=True)
    p.add_argument("--session", required=True)
    p.add_argument("--take", action="store_true")

    p = sub.add_parser("assemble")
    p.add_argument("--id", required=True)

    args = ap.parse_args()
    if args.cmd == "ingest":
        print(json.dumps(create_intake(
            args.surface, args.agent, args.session, args.text,
            owner=args.owner, intake_id=args.id,
            write_records=not args.no_records)))
    elif args.cmd == "register":
        print(json.dumps(register_job(args.intake, args.engine,
                                      args.job, args.kind, args.probe)))
    elif args.cmd == "status":
        rows = S.pg_rows(
            "SELECT id, surface, agent, status, goal_id, pm_task_id "
            "FROM successbrian_os.snappy_intakes WHERE id = %s",
            (args.id,))
        print(json.dumps(rows, default=str))
    elif args.cmd == "deliveries":
        print(json.dumps(pending_deliveries(args.surface, args.session,
                                             take=args.take),
                         default=str))
    elif args.cmd == "assemble":
        print(assemble(args.id))


if __name__ == "__main__":
    main()
