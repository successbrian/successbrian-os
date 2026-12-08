#!/usr/bin/env python3
"""flow_runner — Brian's n8n-style flow layer (pilot, 2026-12-07).

Brian (2026-12-07 21:00 CST): "can we build an N8N style system
customized to this job?" — then 21:01: "Build it — the disposition
flow first, as the pilot."

The complaint this answers: automation in this system is scattered
inside private scripts and agent profiles where nobody can see it.
This layer is the narrow 10% an n8n-style tool would give this job,
built in the common code, license-clean, and visible:

  * FLOWS ARE DATA — definitions live in successbrian_os.flows /
    flow_steps (Postgres, beside program_registry and the QA
    checks — every other registry in this system lives there, so
    the board, QA, and any agent read them with the same
    connection; no new file format to drift).
  * AN EXECUTOR — this script. Loads a flow, runs its steps in
    order, passes a shared context between steps.
  * A RUN RECORD PER STEP — successbrian_os.flow_runs: flow, step,
    started/finished, result counts (jsonb), error. A failed step
    stops the flow and is recorded as failed — never silently
    skipped.
  * A BOARD — one plain HTML page regenerated after every run
    (/home/agents/workspace/flow-board/index.html): the flows,
    their triggers, and what each step of the last runs did.

Flow #1 is "disposition": the clerk's disposition pipeline
(board/clerk_disposition.py) expressed as a flow. Its steps CALL
that module's public functions (fetch_pile / fetch_residue /
run / pile_count) — nothing is reimplemented here. Escalation
itself happens inside clerk_disposition.run(); this flow's
"escalate" step verifies every residue capture is actually
sitting in Brian's inbox (pending_questions), so the board shows
the proof, not just the claim.

Guardrails inherited, untouched: system dispositions cite their
precedent and can never read as Brian's ruling; parks are
recoverable; nothing is deleted; residue is escalated, never
dispositioned.

Usage:
  flow_runner.py seed            create store + seed flow defs
  flow_runner.py list            flows + last run summary
  flow_runner.py run <name>      execute a flow, record, board
  flow_runner.py board           regenerate the board only
  flow_runner.py selftest        toy-flow proof of the machinery
"""

import html
import json
import sys
import uuid
from datetime import datetime, timezone

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
sys.path.insert(0, "/home/successbrian/successbrian-os/board")

from sbos_common import pg_exec, pg_one, pg_rows  # noqa: E402

DB = "ecosystem_central"
BOARD_PATH = "/home/agents/workspace/flow-board/index.html"

STORE_DDL = """
create table if not exists successbrian_os.flows (
  id serial primary key,
  name text not null unique,
  description text,
  trigger_kind text not null default 'manual',
  trigger_spec text,
  enabled boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create table if not exists successbrian_os.flow_steps (
  id serial primary key,
  flow_name text not null
    references successbrian_os.flows(name),
  position integer not null,
  name text not null,
  handler text not null,
  args jsonb not null default '{}'::jsonb,
  unique (flow_name, position)
);
create table if not exists successbrian_os.flow_runs (
  id serial primary key,
  run_id uuid not null,
  flow_name text not null,
  step_name text not null,
  step_position integer not null,
  status text not null default 'running',
  counts jsonb,
  error text,
  started_at timestamptz not null default now(),
  finished_at timestamptz
);
create index if not exists flow_runs_flow_idx
  on successbrian_os.flow_runs (flow_name, started_at desc);
create index if not exists flow_runs_run_idx
  on successbrian_os.flow_runs (run_id);
grant select, insert, update on successbrian_os.flows,
  successbrian_os.flow_steps, successbrian_os.flow_runs
  to successbrian;
grant usage, select on sequence successbrian_os.flows_id_seq,
  successbrian_os.flow_steps_id_seq,
  successbrian_os.flow_runs_id_seq to successbrian;
"""


def ensure_store():
    for stmt in STORE_DDL.split(";"):
        if stmt.strip():
            pg_exec(stmt, dbname=DB)


# ------------------------------------------------------------------
# Handlers. Signature: handler(ctx, args) -> dict of counts.
# ctx carries {"run_id", "run_started", "steps": {name: counts}}.
# ------------------------------------------------------------------

def _cd():
    import clerk_disposition as cd
    return cd


def h_disposition_fetch(ctx, args):
    """Inventory: the pile, the aged slice the sweep can act on,
    and the residue set — all from clerk_disposition itself."""
    cd = _cd()
    return {
        "pile_total": cd.pile_count(),
        "aged_undispositioned": len(cd.fetch_pile()),
        "residue_waiting": len(cd.fetch_residue()),
    }


def h_disposition_classify(ctx, args):
    """Dry-run classification: clerk_disposition.run(apply=False)
    renders every would-be disposition, writes nothing."""
    cd = _cd()
    counts, _examples = cd.run(apply=False)
    return dict(counts)


def h_disposition_execute(ctx, args):
    """Execute: clerk_disposition.run(apply=True) — classifies,
    dispositions by precedent, escalates residue, all inside the
    machinery's own code (its guardrails, its audit table)."""
    cd = _cd()
    counts, _examples = cd.run(apply=True)
    return dict(counts)


def h_disposition_escalate(ctx, args):
    """Verify the residue leg landed: every residue capture must
    have an open pending_questions row carrying the disposition
    pass's dedupe marker (the same marker escalate() writes).
    Escalation itself runs inside clerk_disposition.run(); this
    step is the read-back proof, per Brian's verify-by-read-back
    rule."""
    cd = _cd()
    rows = cd.fetch_residue()
    queued = 0
    for r in rows:
        marker = "capture-disposition:capture-%d" % r["id"]
        n = pg_one(
            "SELECT count(*) FROM successbrian_os.pending_questions "
            "WHERE status = 'open' AND context LIKE %s",
            ("%" + marker + "%",), dbname=DB)
        if n:
            queued += 1
    return {
        "residue_total": len(rows),
        "in_brian_inbox": queued,
        "unescalated": len(rows) - queued,
    }


def h_disposition_report(ctx, args):
    """Close the loop: pile after, plus every disposition audit
    row written since this run started (the flow's own stamps and
    any point-of-verdict dispositions that landed meanwhile —
    atlas.capture_dispositions is the shared audit)."""
    cd = _cd()
    written = pg_one(
        "SELECT count(*) FROM atlas.capture_dispositions "
        "WHERE created_at >= %s",
        (ctx["run_started"],), dbname=DB)
    return {
        "pile_after": cd.pile_count(),
        "audit_rows_since_run_start": written,
    }


def h_toy_first(ctx, args):
    return {"produced": int(args.get("n", 3))}


def h_toy_second(ctx, args):
    seen = ctx["steps"]["first"]["produced"]
    return {"consumed": seen, "doubled": seen * 2}


def h_toy_fail(ctx, args):
    raise RuntimeError("toy failure, on purpose (selftest)")


HANDLERS = {
    "disposition.fetch": h_disposition_fetch,
    "disposition.classify": h_disposition_classify,
    "disposition.execute": h_disposition_execute,
    "disposition.escalate_check": h_disposition_escalate,
    "disposition.report": h_disposition_report,
    "toy.first": h_toy_first,
    "toy.second": h_toy_second,
    "toy.fail": h_toy_fail,
}

# ------------------------------------------------------------------
# Flow definitions (seeded as data; the store is the record).
# ------------------------------------------------------------------

SEED_FLOWS = [
    {
        "name": "disposition",
        "description": (
            "The clerk's disposition pipeline as a flow: inventory "
            "the triaged-undispositioned pile, classify on "
            "precedent, execute the dispositions, verify residue "
            "escalation, report. Calls board/clerk_disposition.py; "
            "the point-of-verdict leg (verdict_applier) handles "
            "fresh captures in-cycle — this flow is the visible "
            "sweep + proof over the same machinery."),
        "trigger_kind": "interval",
        "trigger_spec": ("every 30 min at :17/:47 CT (offset from "
                         "the verdict_applier cycle at :07/:37)"),
        "enabled": True,
        "steps": [
            ("fetch", "disposition.fetch", {}),
            ("classify", "disposition.classify", {}),
            ("execute", "disposition.execute", {"apply": True}),
            ("escalate", "disposition.escalate_check", {}),
            ("report", "disposition.report", {}),
        ],
    },
    {
        "name": "selftest-toy",
        "description": ("Executor selftest: two toy steps proving "
                        "ordering, context passing, and run "
                        "records. Never enabled for scheduling."),
        "trigger_kind": "manual",
        "trigger_spec": "flow_runner.py selftest only",
        "enabled": False,
        "steps": [
            ("first", "toy.first", {"n": 3}),
            ("second", "toy.second", {}),
        ],
    },
]


def seed():
    ensure_store()
    for f in SEED_FLOWS:
        pg_exec(
            "INSERT INTO successbrian_os.flows "
            "(name, description, trigger_kind, trigger_spec, "
            "enabled) VALUES (%s, %s, %s, %s, %s) "
            "ON CONFLICT (name) DO UPDATE SET "
            "description = EXCLUDED.description, "
            "trigger_kind = EXCLUDED.trigger_kind, "
            "trigger_spec = EXCLUDED.trigger_spec, "
            "enabled = EXCLUDED.enabled, updated_at = now()",
            (f["name"], f["description"], f["trigger_kind"],
             f["trigger_spec"], f["enabled"]), dbname=DB)
        pg_exec(
            "DELETE FROM successbrian_os.flow_steps "
            "WHERE flow_name = %s", (f["name"],), dbname=DB)
        for i, (sname, handler, args) in enumerate(f["steps"], 1):
            pg_exec(
                "INSERT INTO successbrian_os.flow_steps "
                "(flow_name, position, name, handler, args) "
                "VALUES (%s, %s, %s, %s, %s::jsonb)",
                (f["name"], i, sname, handler, json.dumps(args)),
                dbname=DB)


def load_flow(name):
    row = pg_one(
        "SELECT name, description, trigger_kind, trigger_spec, "
        "enabled FROM successbrian_os.flows WHERE name = %s",
        (name,), dbname=DB)
    if not row:
        return None, []
    steps = pg_rows(
        "SELECT position, name, handler, args FROM "
        "successbrian_os.flow_steps WHERE flow_name = %s "
        "ORDER BY position", (name,), dbname=DB)
    flow = dict(name=row[0], description=row[1],
                trigger_kind=row[2], trigger_spec=row[3],
                enabled=row[4])
    step_list = [dict(position=s[0], name=s[1], handler=s[2],
                      args=s[3] or {}) for s in steps]
    return flow, step_list


# ------------------------------------------------------------------
# Executor
# ------------------------------------------------------------------

def _record_start(run_id, flow_name, step):
    return pg_one(
        "INSERT INTO successbrian_os.flow_runs "
        "(run_id, flow_name, step_name, step_position, status) "
        "VALUES (%s, %s, %s, %s, 'running') RETURNING id",
        (str(run_id), flow_name, step["name"], step["position"]),
        dbname=DB)


def _record_finish(row_id, status, counts=None, error=None):
    pg_exec(
        "UPDATE successbrian_os.flow_runs SET finished_at = now(), "
        "status = %s, counts = %s::jsonb, error = %s WHERE id = %s",
        (status, json.dumps(counts) if counts is not None else None,
         error, row_id), dbname=DB)


def run_steps(flow_name, steps, ctx):
    """Run steps in order against ctx; one run record per step.
    Returns (ok, results). Stops at the first failure."""
    results = {}
    for step in steps:
        row_id = _record_start(ctx["run_id"], flow_name, step)
        try:
            handler = HANDLERS[step["handler"]]
            counts = handler(ctx, step["args"]) or {}
            counts = {k: (v if isinstance(v, (int, float, str))
                          else str(v)) for k, v in counts.items()}
        except Exception as exc:  # recorded, never swallowed
            _record_finish(row_id, "failed",
                           error="%s: %s" % (type(exc).__name__, exc))
            results[step["name"]] = {"status": "failed",
                                     "error": str(exc)}
            return False, results
        _record_finish(row_id, "ok", counts=counts)
        ctx["steps"][step["name"]] = counts
        results[step["name"]] = {"status": "ok", "counts": counts}
    return True, results


def run_flow(name, force=False):
    ensure_store()
    seed()
    flow, steps = load_flow(name)
    if flow is None:
        print("flow_runner: no such flow: %s" % name)
        return 2
    if not flow["enabled"] and not force:
        print("flow_runner: flow %s is disabled (use --force)"
              % name)
        return 2
    if not steps:
        print("flow_runner: flow %s has no steps" % name)
        return 2
    ctx = {"run_id": uuid.uuid4(),
           "run_started": datetime.now(timezone.utc),
           "steps": {}}
    ok, results = run_steps(name, steps, ctx)
    render_board()
    print("flow %s run %s: %s"
          % (name, str(ctx["run_id"])[:8], "OK" if ok else "FAILED"))
    for sname, r in results.items():
        if r["status"] == "ok":
            print("  %-10s ok     %s" % (sname, r["counts"]))
        else:
            print("  %-10s FAILED %s" % (sname, r["error"]))
    return 0 if ok else 1


# ------------------------------------------------------------------
# Board
# ------------------------------------------------------------------

def _fmt_counts(counts):
    if not counts:
        return ""
    return ", ".join("%s=%s" % (k, counts[k])
                     for k in sorted(counts))


def render_board():
    ensure_store()
    flows = pg_rows(
        "SELECT name, description, trigger_kind, trigger_spec, "
        "enabled FROM successbrian_os.flows ORDER BY name",
        dbname=DB)
    parts = [
        "<!DOCTYPE html>",
        "<html><head><meta charset='utf-8'>",
        "<title>SuccessBrian OS — Flow Board</title>",
        "<style>body{font-family:system-ui,sans-serif;margin:2em;"
        "max-width:60em;color:#222}h1{font-size:1.4em}"
        "h2{font-size:1.15em;margin-top:1.6em}"
        "table{border-collapse:collapse;margin:.5em 0}"
        "td,th{border:1px solid #bbb;padding:.3em .6em;"
        "text-align:left;font-size:.92em}"
        ".fail{color:#b00;font-weight:bold}.ok{color:#060}"
        ".meta{color:#555;font-size:.9em}</style></head><body>",
        "<h1>SuccessBrian OS — Flow Board</h1>",
        "<p class='meta'>Generated %s by board/flow_runner.py. "
        "Flows are data in successbrian_os.flows; every step of "
        "every run is recorded in successbrian_os.flow_runs.</p>"
        % datetime.now().strftime("%Y-%m-%d %H:%M:%S %Z"),
    ]
    for (name, desc, tkind, tspec, enabled) in flows:
        parts.append("<h2>%s %s</h2>" % (
            html.escape(name),
            "" if enabled else "<span class='meta'>(disabled)"
                               "</span>"))
        parts.append("<p>%s</p>" % html.escape(desc or ""))
        parts.append("<p class='meta'>Trigger: %s — %s</p>"
                     % (html.escape(tkind or ""),
                        html.escape(tspec or "")))
        steps = pg_rows(
            "SELECT position, name, handler FROM "
            "successbrian_os.flow_steps WHERE flow_name = %s "
            "ORDER BY position", (name,), dbname=DB)
        if steps:
            parts.append("<p class='meta'>Steps: %s</p>" % " → ".join(
                "%s (%s)" % (html.escape(s[1]), html.escape(s[2]))
                for s in steps))
        runs = pg_rows(
            "SELECT run_id, step_name, status, counts, error, "
            "started_at, finished_at FROM "
            "successbrian_os.flow_runs WHERE flow_name = %s "
            "ORDER BY started_at DESC LIMIT 25", (name,),
            dbname=DB)
        if not runs:
            parts.append("<p class='meta'>No runs recorded yet.</p>")
            continue
        parts.append("<table><tr><th>Run</th><th>Step</th>"
                     "<th>Status</th><th>Counts</th><th>Error</th>"
                     "<th>Started</th></tr>")
        seen_runs = []
        for (run_id, sname, status, counts, error, started,
             _fin) in runs:
            if run_id not in seen_runs:
                seen_runs.append(run_id)
            cls = "fail" if status == "failed" else "ok"
            parts.append(
                "<tr><td>%s</td><td>%s</td>"
                "<td class='%s'>%s</td><td>%s</td><td>%s</td>"
                "<td>%s</td></tr>"
                % (html.escape(str(run_id)[:8]),
                   html.escape(sname), cls, html.escape(status),
                   html.escape(_fmt_counts(counts)),
                   html.escape(error or ""),
                   html.escape(str(started))))
        parts.append("</table>")
        parts.append("<p class='meta'>Runs shown: %s</p>"
                     % ", ".join(str(r)[:8] for r in seen_runs))
    parts.append("</body></html>")
    import os
    os.makedirs(os.path.dirname(BOARD_PATH), exist_ok=True)
    with open(BOARD_PATH, "w") as fh:
        fh.write("\n".join(parts))
    return BOARD_PATH


# ------------------------------------------------------------------
# Selftest
# ------------------------------------------------------------------

def selftest():
    failures = []

    def check(label, cond):
        if not cond:
            failures.append(label)
        print("  %-34s %s" % (label, "ok" if cond else "FAIL"))

    ensure_store()
    seed()
    # Toy flow: ordering, context passing, run records.
    flow, steps = load_flow("selftest-toy")
    check("toy flow loads", flow is not None and len(steps) == 2)
    ctx = {"run_id": uuid.uuid4(),
           "run_started": datetime.now(timezone.utc), "steps": {}}
    ok, results = run_steps("selftest-toy", steps, ctx)
    check("toy run succeeds", ok)
    check("context passed step1->step2",
          results.get("second", {}).get("counts", {}).get(
              "consumed") == 3)
    rows = pg_rows(
        "SELECT step_name, status FROM successbrian_os.flow_runs "
        "WHERE run_id = %s ORDER BY step_position",
        (str(ctx["run_id"]),), dbname=DB)
    check("one run record per step",
          [r[0] for r in rows] == ["first", "second"]
          and all(r[1] == "ok" for r in rows))
    # Failure semantics: a failing step stops the flow, recorded.
    bad_steps = [
        dict(position=1, name="boom", handler="toy.fail", args={}),
        dict(position=2, name="never", handler="toy.first",
             args={}),
    ]
    ctx2 = {"run_id": uuid.uuid4(),
            "run_started": datetime.now(timezone.utc), "steps": {}}
    ok2, _ = run_steps("selftest-toy", bad_steps, ctx2)
    rows2 = pg_rows(
        "SELECT step_name, status, error FROM "
        "successbrian_os.flow_runs WHERE run_id = %s",
        (str(ctx2["run_id"]),), dbname=DB)
    check("failing step stops the flow",
          not ok2 and len(rows2) == 1
          and rows2[0][1] == "failed"
          and "on purpose" in (rows2[0][2] or ""))
    render_board()
    if failures:
        print("FLOW_RUNNER_SELFTEST_FAIL: %s" % ", ".join(failures))
        return 1
    print("FLOW_RUNNER_SELFTEST_OK")
    return 0


def list_flows():
    ensure_store()
    seed()
    flows = pg_rows(
        "SELECT name, enabled, trigger_kind, trigger_spec FROM "
        "successbrian_os.flows ORDER BY name", dbname=DB)
    for (name, enabled, tkind, tspec) in flows:
        last = pg_one(
            "SELECT max(started_at) FROM successbrian_os.flow_runs "
            "WHERE flow_name = %s", (name,), dbname=DB)
        bad = pg_one(
            "SELECT count(*) FROM successbrian_os.flow_runs "
            "WHERE flow_name = %s AND status = 'failed'",
            (name,), dbname=DB)
        print("%-16s %-8s %-9s last run: %s  failed steps: %s"
              % (name, "enabled" if enabled else "disabled",
                 tkind, last, bad))
        print("                 %s" % (tspec or ""))
    return 0


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    cmd = args[0]
    if cmd == "seed":
        seed()
        print("flow store seeded")
        return 0
    if cmd == "list":
        return list_flows()
    if cmd == "board":
        print("board written: %s" % render_board())
        return 0
    if cmd == "selftest":
        return selftest()
    if cmd == "run" and len(args) >= 2:
        return run_flow(args[1], force="--force" in args)
    print("usage: flow_runner.py "
          "seed|list|board|selftest|run <name> [--force]")
    return 2


if __name__ == "__main__":
    sys.exit(main())
