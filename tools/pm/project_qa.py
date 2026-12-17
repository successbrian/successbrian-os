#!/usr/bin/env python3
"""Project registry + long-term QA — Brian's rule (2026-10-24).

When Brian asks Spencer (or any agent) to do something that is a
PROJECT, the project gets registered here, in SuccessBrian OS — so the
ecosystem tracks it after the conversation ends, and Spencer and the
other agents can QA-test it long term.

A project is a row in successbrian_os.pm_projects. Its QA checks are
rows in pm_project_checks, each with its own cadence:
  * command  — run an argv list; pass = exit 0 (+ optional substring).
  * http     — GET a URL; pass = expected status (+ optional substring).
  * judgment — filed as a Morpheus-sized PM step (kind 'judgment');
               pass/fail reconciles when the worker finishes it.

The runner (run-due, cron every 30 min) executes due checks, records
every run in pm_project_qa_runs, and on failure files a PM repair step
(deduped) and writes a decision. A check that passes again closes its
own repair step. Registration itself writes a decision, so a project
Brian asked for is on the record from minute one — never just a chat
promise. Deterministic code; judgment checks route through the
Morpheus worker like everything else.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pm_core  # noqa: E402

REPO = os.path.expanduser("~/successbrian-os")


def dict_conn():
    import psycopg2.extras
    return pm_core.psycopg2.connect(
        dbname="ecosystem_central", host="localhost",
        cursor_factory=psycopg2.extras.RealDictCursor)


def ensure_schema(cur):
    cur.execute(
        """CREATE TABLE IF NOT EXISTS successbrian_os.pm_projects (
             project_key TEXT PRIMARY KEY, title TEXT NOT NULL,
             requested_by TEXT, owner_agent TEXT,
             status TEXT NOT NULL DEFAULT 'active',
             description TEXT,
             created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
             updated_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
    cur.execute(
        """CREATE TABLE IF NOT EXISTS successbrian_os.pm_project_checks (
             id SERIAL PRIMARY KEY,
             project_key TEXT NOT NULL
               REFERENCES successbrian_os.pm_projects(project_key),
             check_key TEXT NOT NULL, title TEXT NOT NULL,
             check_type TEXT NOT NULL
               CHECK (check_type IN ('command','http','judgment')),
             spec JSONB NOT NULL DEFAULT '{}'::jsonb,
             interval_s INT NOT NULL DEFAULT 86400,
             enabled BOOLEAN NOT NULL DEFAULT true,
             last_run_at TIMESTAMPTZ, last_status TEXT,
             next_due_at TIMESTAMPTZ,
             created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
             UNIQUE (project_key, check_key))""")
    cur.execute(
        """CREATE TABLE IF NOT EXISTS successbrian_os.pm_project_qa_runs (
             id SERIAL PRIMARY KEY,
             check_id INT NOT NULL
               REFERENCES successbrian_os.pm_project_checks(id),
             ran_at TIMESTAMPTZ NOT NULL DEFAULT now(),
             status TEXT NOT NULL, detail JSONB,
             pm_step_key TEXT)""")


def register_project(cur, key, title, requested_by=None, owner=None,
                     description=None, registrar="spencer"):
    cur.execute(
        """INSERT INTO successbrian_os.pm_projects
             (project_key, title, requested_by, owner_agent, description)
           VALUES (%s, %s, %s, %s, %s)
           ON CONFLICT (project_key) DO UPDATE
             SET title=EXCLUDED.title, updated_at=now()
           RETURNING project_key""", (key, title, requested_by, owner,
                                      description))
    pm_core.decide(
        cur, registrar,
        f"Registered project '{key}' ({title}) in SuccessBrian OS for "
        f"long-term tracking and QA",
        why=f"requested_by={requested_by or 'unknown'}; "
            f"owner={owner or 'unassigned'}",
        origin="system")
    _schedule_proving(cur, key, title, description, registrar)
    return key


def _schedule_proving(cur, key, title, description, registrar):
    """Atlas-owned proving (Brian, 2026-12-07: "atlas needs to
    hold it up to testing after a build"). Every registered
    build/fix gets, at registration, a dated verification held
    by Atlas: an improvement_log due-queue row carrying the
    build's claim (intent) and its due date, and an Atlas task
    node (task:verify:<key>) that holds the item in Atlas's
    record until a verdict is rendered against live evidence.
    The builder never grades itself -- the verdict is rendered
    later, against the claim, by the seat that takes the due
    check. Before this hook the queue was fed only by one
    seat's manual habit: 50 of 81 projects registered
    2026-11-27..12-07 had no verification scheduled at all.
    Idempotent: re-registration never duplicates either record.
    """
    if "selftest" in key:
        return
    kind = "fix" if key.startswith("fix-") else "build"
    intent = (description or title or "").strip()
    cur.execute(
        """INSERT INTO successbrian_os.improvement_log
             (agent, kind, project_ref, title, what_changed,
              intent, check_due_at)
           SELECT %s, %s, %s, %s, %s, %s, now() + interval '7 days'
           WHERE NOT EXISTS (SELECT 1 FROM
             successbrian_os.improvement_log
             WHERE project_ref = %s)""",
        (registrar, kind, key, title, title, intent, key))
    node_key = f"task:verify:{key}"
    details = json.dumps({
        "kind": "proving-verification", "owner": "atlas",
        "project_ref": key, "intent": intent,
        "due": "registration + 7 days "
               "(improvement_log check_due_at)",
        "found_by": "project_qa.register_project"})
    cur.execute(
        """INSERT INTO atlas.nodes
             (node_key, node_type, name, status, details)
           SELECT %s, 'atlas_task', %s, 'queued', %s::jsonb
           WHERE NOT EXISTS (SELECT 1 FROM atlas.nodes
                             WHERE node_key = %s)""",
        (node_key,
         f"Verify build/fix against its claim: {title}",
         details, node_key))


def add_check(cur, project, check_key, title, check_type, spec, interval_s):
    if check_type == "judgment":
        # Creator-side validation (Fix 2, 2026-12-08): a judgment
        # check with no instruction spelling can only ever produce
        # malformed judgment steps — the 81 needs-payload failures
        # of Oct-Nov 2026 were born at this door. Refuse it here,
        # where the definition is written, not at the worker.
        spec = spec or {}
        instruction = (spec.get("instruction") or spec.get("judge")
                       or spec.get("prompt") or "")
        if not str(instruction).strip():
            raise ValueError(
                "judgment check spec has no instruction "
                "(instruction/judge/prompt) — refusing to register a "
                "check that can only fail as a malformed judgment step")
        # Same door, second leaf (2026-12-09): output_keys must be
        # a non-empty list of key names. A string or empty list
        # manufactures malformed steps at the worker — a permanent
        # definition error, refused here like the missing
        # instruction above.
        keys = spec.get("output_keys")
        if keys is not None and (
                not isinstance(keys, list) or not keys
                or any(not isinstance(k, str) or not k.strip()
                       for k in keys)):
            raise ValueError(
                "judgment check spec output_keys must be a non-empty "
                "list of key names — refusing to register a check "
                "whose steps would be malformed at the worker")
    if check_type == "command":
        # Same door, command leaf (2026-12-11, QA 961): the runner
        # execs spec.cmd as an argv list and reads spec.contains.
        # A shell-string cmd (or an 'expect' key) registers cleanly
        # and then fails forever with FileNotFoundError — a
        # definition error, refused here where it is written.
        spec = spec or {}
        cmd = spec.get("cmd")
        if (not isinstance(cmd, list) or not cmd
                or any(not isinstance(a, str) or not a for a in cmd)):
            raise ValueError(
                "command check spec.cmd must be a non-empty argv "
                "list of strings (e.g. [\"bash\", \"-lc\", \"...\"]) "
                "— refusing to register a check that can only fail "
                "as a malformed command")
        if "expect" in spec:
            raise ValueError(
                "command check spec uses 'expect' — use 'contains' "
                "for the stdout token (legacy specs are honored by "
                "the runner, new specs stay canonical)")
        # expect_contains leaf (2026-12-17, QA pile triage): 19
        # live specs used this spelling and the runner ignored it,
        # so their token was never enforced. Normalize it to the
        # canonical key at the door; the runner also honors the
        # legacy spelling in already-registered specs.
        if "expect_contains" in spec:
            if spec.get("contains") not in (None,
                                            spec["expect_contains"]):
                raise ValueError(
                    "command check spec carries both 'contains' and "
                    "a different 'expect_contains' — refusing an "
                    "ambiguous stdout token")
            spec = dict(spec)
            spec["contains"] = spec.pop("expect_contains")
        contains = spec.get("contains")
        if contains is not None and not isinstance(contains, str):
            raise ValueError(
                "command check spec.contains must be a string")
    cur.execute(
        """INSERT INTO successbrian_os.pm_project_checks
             (project_key, check_key, title, check_type, spec, interval_s,
              next_due_at)
           VALUES (%s, %s, %s, %s, %s::jsonb, %s, now())
           ON CONFLICT (project_key, check_key) DO UPDATE
             SET title=EXCLUDED.title, check_type=EXCLUDED.check_type,
                 spec=EXCLUDED.spec,
                 interval_s=EXCLUDED.interval_s, enabled=true
           RETURNING id""", (project, check_key, title, check_type,
                             json.dumps(spec), interval_s))
    row = cur.fetchone()
    return row["id"] if isinstance(row, dict) else row[0]


def record_run(cur, check_id, status, detail=None, pm_step_key=None):
    cur.execute(
        """INSERT INTO successbrian_os.pm_project_qa_runs
             (check_id, status, detail, pm_step_key)
           VALUES (%s, %s, %s::jsonb, %s)""",
        (check_id, status, json.dumps(detail or {}), pm_step_key))


def mark_check(cur, check, status, advance=True):
    if advance:
        cur.execute(
            """UPDATE successbrian_os.pm_project_checks
                  SET last_run_at=now(), last_status=%s,
                      next_due_at=now() + (%s || ' seconds')::interval
                WHERE id=%s""", (status, str(check["interval_s"]), check["id"]))
    else:
        cur.execute(
            """UPDATE successbrian_os.pm_project_checks
                  SET last_run_at=now(), last_status=%s WHERE id=%s""",
            (status, check["id"]))


def repair_step_key(check):
    return f"qa-fail-{check['project_key']}-{check['check_key']}"


def on_fail(cur, check, detail):
    key = repair_step_key(check)
    cur.execute(
        "SELECT 1 FROM successbrian_os.pm_steps WHERE step_key=%s "
        "AND status IN ('queued','running','held_brian')", (key,))
    if cur.fetchone() is None:
        pm_core.add_step(
            cur, key,
            f"QA failing: {check['project_key']}/{check['check_key']} — "
            f"{check['title']}", kind="repair", origin="system", priority=75,
            payload={"qa_check_id": check["id"], "detail": detail})
    if check["last_status"] != "fail":
        pm_core.decide(cur, "project-qa",
                       f"QA FAIL: {check['project_key']}/"
                       f"{check['check_key']} — repair step filed",
                       origin="system")


def on_pass(cur, check):
    key = repair_step_key(check)
    cur.execute(
        "SELECT status FROM successbrian_os.pm_steps WHERE step_key=%s", (key,))
    row = cur.fetchone()
    if row and (row["status"] if isinstance(row, dict) else row[0]) \
            in ("queued", "running", "held_brian"):
        pm_core.finish(cur, key, "done", {"note": "QA passing again"})
    if check["last_status"] == "fail":
        pm_core.decide(cur, "project-qa",
                       f"QA PASS again: {check['project_key']}/"
                       f"{check['check_key']} — repair step closed",
                       origin="system")


def run_command_check(spec):
    cmd = spec.get("cmd") or []
    if not cmd:
        return "fail", {"why": "command check without spec.cmd"}
    try:
        proc = subprocess.run(cmd, cwd=spec.get("cwd", REPO),
                              capture_output=True, text=True,
                              stdin=subprocess.DEVNULL,
                              timeout=int(spec.get("timeout_s", 300)))
        detail = {"exit": proc.returncode,
                  "stdout_tail": (proc.stdout or "")[-800:],
                  "stderr_tail": (proc.stderr or "")[-400:]}
        ok = proc.returncode == 0
        # Legacy token spellings (2026-12-17): registered specs
        # carrying expect_contains/expect meant the token to be
        # enforced; ignoring it was a false-green leaf.
        token = (spec.get("contains") or spec.get("expect_contains")
                 or spec.get("expect"))
        if ok and token:
            ok = token in (proc.stdout or "")
            detail["contains"] = token
        return ("pass" if ok else "fail"), detail
    except Exception as e:
        return "fail", {"why": f"{type(e).__name__}: {e}"}


def run_http_check(spec):
    url = spec.get("url")
    if not url:
        return "fail", {"why": "http check without spec.url"}
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            body = r.read().decode("utf-8", "replace")
            status = r.status
        ok = status == int(spec.get("expect_status", 200))
        if ok and spec.get("contains"):
            ok = spec["contains"] in body
        return ("pass" if ok else "fail"), {"status": status, "url": url}
    except Exception as e:
        return "fail", {"why": f"{type(e).__name__}: {e}", "url": url}


def _judgment_verdict(result):
    """Honor a judge's verdict when the reply carries one.

    The Morpheus worker finishes a step 'done' whenever the reply
    is well-formed JSON holding the required keys — it never reads
    the verdict. A verdict of fail recorded as pass would be a
    false green, so the runner reads it here. No verdict key means
    the check's contract is the output itself (e.g. a snapshot),
    and done still passes, as before.
    """
    parsed = None
    if isinstance(result, dict):
        inner = result.get("parsed")
        parsed = inner if isinstance(inner, dict) else result
    if not isinstance(parsed, dict) or "verdict" not in parsed:
        return None
    v = parsed.get("verdict")
    if isinstance(v, bool):
        return "pass" if v else "fail"
    s = str(v).strip().lower().replace("_", " ")
    if s in ("unknown", "needs review", "insufficient evidence",
             "inconclusive", "cannot determine", "undetermined"):
        # The unknown escape (2026-12-09): a judged outcome in the
        # house enum, returned as itself so the collect path can
        # record it — never folded into fail.
        return "unknown"
    return ("pass" if s
            in ("pass", "passed", "ok", "true", "yes") else "fail")


def _row_vals(r):
    return list(r.values()) if isinstance(r, dict) else list(r)


def gather_evidence(spec):
    """Live evidence for a judgment packet (gap C8, 2026-11-27).

    Judgment steps judge from instruction + a static context
    string, so a check asserting database facts forced its judge
    to guess — and judges occasionally asserted false premises
    (check 497: 'fewer than 10 terminal jobs since deploy' against
    tables holding 2,105). A spec may now carry ONE live-evidence
    source, gathered by the runner at dispatch time and appended
    to the packet as ground truth:
      evidence_cmd — argv list (same trust posture as command
                     checks); stdout+stderr, capped at 6000 chars.
      evidence_sql — a single SELECT/WITH query, run read-only on
                     a fresh connection; up to 50 rows.
    Failure to gather is stated IN the packet (UNAVAILABLE), never
    silently omitted — a judge that knows it has no evidence can
    say so instead of inventing a premise.
    """
    cmd = spec.get("evidence_cmd")
    sql = spec.get("evidence_sql")
    if not cmd and not sql:
        return ""
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    try:
        if cmd:
            out = subprocess.run(
                cmd, capture_output=True, text=True,
                timeout=int(spec.get("evidence_timeout_s", 60)))
            body = (out.stdout or "") + (out.stderr or "")
        else:
            q = sql.strip().rstrip(";")
            if not q.lower().startswith(("select", "with")):
                return ("LIVE EVIDENCE: UNAVAILABLE (evidence_sql "
                        "is not a SELECT/WITH query; refused)")
            c2 = dict_conn()
            cur2 = c2.cursor()
            cur2.execute("SET TRANSACTION READ ONLY")
            cur2.execute(q)
            cols = [d[0] for d in cur2.description]
            rows = cur2.fetchmany(50)
            lines = [" | ".join(str(x) for x in _row_vals(r))
                     for r in rows]
            body = " | ".join(cols) + "\n" + "\n".join(lines)
            c2.rollback()
            c2.close()
    except Exception as exc:  # gathering must never kill dispatch
        return (f"LIVE EVIDENCE: UNAVAILABLE ({type(exc).__name__}: "
                f"{exc}) — judge only what the instruction and "
                "context prove; if the claim needs this evidence, "
                "FAIL with evidence stating it was unavailable.")
    body = body.strip()
    if len(body) > 6000:
        body = body[:6000] + "\n[truncated at 6000 chars]"
    return (f"LIVE EVIDENCE (gathered {stamp} by the QA runner at "
            f"dispatch; ground truth over any stale context):\n"
            f"{body}")


def _machinery_cause(result):
    """Classify a finished judgment step's result into a machinery
    cause (2026-12-08 fix stack), or None. Machinery classes are
    the failures of the MACHINERY, not of the judged claim:
    needs_payload (permanent — the step was malformed), missing_keys
    (the reply broke the output contract), timeout (the call never
    returned). Judged verdicts are not machinery failures and never
    classify. New results carry an explicit cause (worker, 2026-12-08);
    older rows classify by their why-string."""
    if not isinstance(result, dict):
        return None
    cause = result.get("cause")
    if cause in ("needs_payload", "missing_keys", "timeout",
                 "packet_too_large"):
        return cause
    why = str(result.get("why") or "")
    if "needs payload" in why or "check spec has no instruction" in why:
        return "needs_payload"
    if why.startswith("missing output keys"):
        return "missing_keys"
    if "TimeoutError" in why or "timed out" in why:
        return "timeout"
    if "packet too large" in why:
        return "packet_too_large"
    return None


# Permanent causes (2026-12-09): definition errors — the step or
# the spec itself is malformed, so the same filing fails the same
# way forever. needs_payload (missing instruction/keys, malformed
# spec) and packet_too_large (deterministic on the payload) are
# permanent; missing_keys / no_json / timeout are transient
# machinery weather. The budget treats the two classes
# differently: a permanent failure is never re-filed while its
# repair step stands.
PERMANENT_CAUSES = ("needs_payload", "packet_too_large")


def _pulse_machinery(check, cause, step_key):
    """One clerk_checkins pulse per machinery-class judgment
    failure (Fix 6, 2026-12-08) — Lyra reads that table; a failed
    step row alone never reached her. Best-effort."""
    try:
        import sbos_common
        sbos_common.pulse(
            "project-qa",
            f"machinery failure [{cause}] "
            f"{check['project_key']}/{check['check_key']} "
            f"(step {step_key})",
            {"class": "machinery", "cause": cause,
             "check": f"{check['project_key']}/{check['check_key']}",
             "step_key": step_key})
    except Exception:
        pass


def _machinery_budget_exhausted(cur, check):
    """Cause-coded failure budget per check (Fix 5, 2026-12-08):
    THREE consecutive machinery-class terminal failures block any
    further judgment filing for the check — one defect must not
    cost one model call per interval forever (the gamma roundtrip
    check re-burned a 900 s timeout across three weeks). Judged
    verdicts never count toward the budget. Blocked only while the
    check's deduped repair step stands open: a closed repair step
    is the intervention, and the next due run files one probe."""
    cur.execute(
        """SELECT status, detail FROM successbrian_os.pm_project_qa_runs
            WHERE check_id=%s AND status IN ('pass','fail','unknown')
            ORDER BY id DESC LIMIT 12""", (check["id"],))
    streak = 0
    latest_cause = None
    for r in cur.fetchall():
        st = r["status"] if isinstance(r, dict) else r[0]
        d = r["detail"] if isinstance(r, dict) else r[1]
        cause = _machinery_cause((d or {}).get("result") or d or {})
        if st == "fail" and cause:
            streak += 1
            if latest_cause is None:
                latest_cause = cause
        else:
            # Any judged outcome — pass, a judged fail, or an
            # unknown verdict (2026-12-09) — breaks the machinery
            # streak: the machinery demonstrably worked.
            break
    if streak < 1:
        return False
    cur.execute(
        "SELECT 1 FROM successbrian_os.pm_steps WHERE step_key=%s "
        "AND status IN ('queued','running','held_brian')",
        (repair_step_key(check),))
    if cur.fetchone() is None:
        return False
    if latest_cause in PERMANENT_CAUSES:
        # Never-retry class (2026-12-09): ONE permanent failure
        # with the repair step standing blocks all further filing
        # — re-filing a definition error only re-buys the same
        # failure. The closed-repair-step probe path above still
        # applies once the repair is worked.
        return True
    return streak >= 3


def run_judgment_check(check, spec):
    """Judgment checks manage their own short-lived connection and
    persist their own outcome; returns (status, detail) where status
    'queued'/'pending' means a Morpheus step is still working."""
    c = dict_conn()
    cur = c.cursor()
    cur.execute(
        """SELECT id, pm_step_key FROM successbrian_os.pm_project_qa_runs
            WHERE check_id=%s AND status='queued' AND pm_step_key IS NOT NULL
            ORDER BY id DESC LIMIT 1""", (check["id"],))
    row = cur.fetchone()
    if row:
        run_id = row["id"] if isinstance(row, dict) else row[0]
        step_key = (row["pm_step_key"] if isinstance(row, dict)
                    else row[1])
        cur.execute("SELECT status, result FROM successbrian_os.pm_steps "
                    "WHERE step_key=%s", (step_key,))
        s = cur.fetchone()
        if s:
            st = s["status"] if isinstance(s, dict) else s[0]
            if st in ("queued", "running"):
                c.commit()
                c.close()
                return "pending", {}
            result = s["result"] if isinstance(s, dict) else s[1]
            verdict = _judgment_verdict(result)
            if st == "done" and verdict is not None:
                status = verdict
            else:
                status = "pass" if st == "done" else "fail"
            detail = {"judgment_step": step_key, "result": result}
            if status == "fail":
                cause = _machinery_cause(result)
                if cause:
                    _pulse_machinery(check, cause, step_key)
            # Close out the queued run row in place. Inserting a
            # fresh outcome row leaves the queued row behind, and
            # the next due run re-collects the same finished step
            # forever instead of filing a new judgment (checks
            # 575 and 133 did exactly this for days).
            cur.execute(
                """UPDATE successbrian_os.pm_project_qa_runs
                      SET status=%s, detail=%s::jsonb, ran_at=now()
                    WHERE id=%s""",
                (status, json.dumps(detail), run_id))
            if status == "fail":
                on_fail(cur, check, detail)
            elif status == "pass":
                on_pass(cur, check)
            # status 'unknown' (2026-12-09): a judged outcome, not
            # a failure — no repair step is filed or closed for
            # it, the machinery budget is untouched (the run row
            # updated above breaks any streak as a judged outcome),
            # and last_status records 'unknown' as the terminal
            # verdict it is.
            mark_check(cur, check, status, advance=True)
            c.commit()
            c.close()
            return status, detail
        # Step row vanished: close the queued run as failed so
        # the next due run files a fresh step instead of
        # re-collecting a ghost.
        detail = {"judgment_step": step_key,
                  "why": "judgment step vanished"}
        cur.execute(
            """UPDATE successbrian_os.pm_project_qa_runs
                  SET status='fail', detail=%s::jsonb, ran_at=now()
                WHERE id=%s""",
            (json.dumps(detail), run_id))
        on_fail(cur, check, detail)
        mark_check(cur, check, "fail", advance=True)
        c.commit()
        c.close()
        return "fail", detail
    # Specs were written over months with three spellings for the
    # same instruction (instruction/judge/prompt), and most never
    # named output_keys. Map the spellings; default the house
    # contract evidence+verdict (evidence before verdict since
    # 2026-12-09 — the judge writes its grounds first).
    instruction = (spec.get("instruction") or spec.get("judge")
                   or spec.get("prompt") or "")
    output_keys = spec.get("output_keys") or ["evidence", "verdict"]
    # Failure budget (Fix 5): a check whose machinery failures hit
    # the cap files nothing until its repair step is worked.
    if _machinery_budget_exhausted(cur, check):
        detail = {"why": "machinery failure budget exhausted — "
                         "judgment step not filed",
                  "cause": "machinery_budget"}
        record_run(cur, check["id"], "blocked", detail)
        # Advance the due time WITHOUT touching last_status: a
        # blocked check's last terminal verdict stands as-is.
        mark_check(cur, check, check["last_status"] or "fail",
                   advance=True)
        c.commit()
        c.close()
        return "blocked", detail
    if isinstance(output_keys, list) and output_keys and any(
            not isinstance(k, str) or not k.strip() for k in output_keys):
        # Malformed contract in an existing spec (2026-12-09):
        # filing it would manufacture a malformed step at the
        # worker. Same treatment as the missing instruction
        # below — a permanent definition failure standing on the
        # check's repair step, never a fresh judgment step.
        detail = {"why": "check spec output_keys malformed",
                  "cause": "needs_payload", "permanent": True}
        record_run(cur, check["id"], "fail", detail)
        on_fail(cur, check, detail)
        mark_check(cur, check, "fail", advance=True)
        c.commit()
        c.close()
        return "fail", detail
    if not str(instruction).strip():
        # Definition failure (Fix 2, 2026-12-08): a spec with no
        # instruction spelling used to file an empty judgment step
        # that failed at the worker, every cycle, as a fake
        # judgment failure. The failure belongs to the broken
        # definition: record it here, once per cycle, and let
        # on_fail raise the repair step against the check itself.
        # Marked permanent (2026-12-09): after the first recorded
        # failure the budget gate above blocks re-recording while
        # the repair step stands — the repair step is the record.
        detail = {"why": "check spec has no instruction",
                  "cause": "needs_payload", "permanent": True}
        record_run(cur, check["id"], "fail", detail)
        on_fail(cur, check, detail)
        mark_check(cur, check, "fail", advance=True)
        c.commit()
        c.close()
        return "fail", detail
    step_key = f"qa-{check['project_key']}-{check['check_key']}-{int(time.time())}"
    context = spec.get("context", "")
    evidence = gather_evidence(spec)
    if evidence:
        context = (context + "\n\n" + evidence).strip()
    pm_core.add_step(
        cur, step_key,
        f"QA judgment: {check['project_key']}/{check['check_key']} — "
        f"{check['title']}", kind="judgment", origin="system", priority=45,
        payload={"instruction": instruction,
                 "context": context,
                 "output_keys": output_keys,
                 "max_tokens": int(spec.get("max_tokens", 800))})
    record_run(cur, check["id"], "queued", {"filed_step": step_key},
               pm_step_key=step_key)
    # last_status stays terminal-only (B27, row 53 partial): stamping
    # queued here hid failing checks from the cycle failing list
    # (check 502, 2026-11-23) — the queued run row above is the
    # pending-state record; the verdict lands via the collect path.
    c.commit()
    c.close()
    return "queued", {"filed_step": step_key}


def fetch_due_checks():
    c = dict_conn()
    cur = c.cursor()
    ensure_schema(cur)
    cur.execute(
        """SELECT * FROM successbrian_os.pm_project_checks
            WHERE enabled AND (next_due_at IS NULL OR next_due_at <= now())
            ORDER BY project_key, check_key""")
    checks = [dict(r) for r in cur.fetchall()]
    c.commit()
    c.close()
    return checks


def persist_result(check, status, detail):
    """Record one finished check on a FRESH connection. The runner never
    holds a database connection open while an external check executes —
    a long check (or one that uses the DB itself) must not strand the
    runner's connection; that is what killed the first live run."""
    c = dict_conn()
    cur = c.cursor()
    cur.execute("SELECT * FROM successbrian_os.pm_project_checks "
                "WHERE id=%s", (check["id"],))
    fresh = cur.fetchone()
    record_run(cur, check["id"], status, detail)
    if status == "fail":
        on_fail(cur, fresh, detail)
    else:
        on_pass(cur, fresh)
    mark_check(cur, fresh, status, advance=True)
    c.commit()
    c.close()


def run_due():
    checks = fetch_due_checks()
    lines = []
    for check in checks:
        spec = check["spec"] or {}
        if check["check_type"] == "command":
            status, detail = run_command_check(spec)
            persist_result(check, status, detail)
        elif check["check_type"] == "http":
            status, detail = run_http_check(spec)
            persist_result(check, status, detail)
        else:
            status, detail = run_judgment_check(check, spec)
        lines.append(f"{check['project_key']}/{check['check_key']}: "
                     f"{status.upper()}")
    for line in lines:
        print(line)
    if not lines:
        print("no QA checks due")
    return lines


def selftest():
    tag = f"project-qa-selftest-{int(time.time())}"
    c = dict_conn()
    cur = c.cursor()
    ensure_schema(cur)
    register_project(cur, tag, "QA selftest project", requested_by="selftest",
                     owner="spencer", registrar="project-qa-selftest")
    add_check(cur, tag, "ok-cmd", "passing command check", "command",
              {"cmd": ["python3", "-c", "print('qa-ok')"],
               "contains": "qa-ok"}, 0)
    add_check(cur, tag, "bad-cmd", "failing command check", "command",
              {"cmd": ["python3", "-c", "import sys; sys.exit(3)"]}, 0)
    c.commit()
    c.close()
    lines = run_due()
    joined = "\n".join(lines)
    assert f"{tag}/ok-cmd: PASS" in joined, lines
    assert f"{tag}/bad-cmd: FAIL" in joined, lines
    print("PASS project registered; passing check recorded as pass")
    c = dict_conn()
    cur = c.cursor()
    cur.execute(
        "SELECT 1 FROM successbrian_os.pm_steps WHERE step_key=%s "
        "AND status IN ('queued','running','held_brian')",
        (f"qa-fail-{tag}-bad-cmd",))
    assert cur.fetchone() is not None, "repair step not filed on QA failure"
    print("PASS QA failure filed a repair step in the PM")
    # 2026-12-08 fix stack: add_check refuses an instruction-less
    # judgment spec at the door (Fix 2).
    try:
        add_check(cur, tag, "no-instr", "instruction-less judgment",
                  "judgment", {"output_keys": ["verdict"]}, 0)
        raise AssertionError(
            "add_check accepted an instruction-less judgment spec")
    except ValueError:
        print("PASS add_check refuses a judgment spec with no "
              "instruction (Fix 2)")
    # 2026-12-11: add_check refuses a shell-string command spec
    # (QA 961's definition error) at the door.
    try:
        add_check(cur, tag, "string-cmd", "shell-string command",
                  "command",
                  {"cmd": "echo qa-ok", "expect": "qa-ok"}, 0)
        raise AssertionError(
            "add_check accepted a shell-string command spec")
    except ValueError:
        print("PASS add_check refuses a shell-string command spec "
              "(QA 961 leaf)")
    # 2026-12-17: legacy expect_contains tokens are enforced by
    # the runner, and add_check normalizes expect_contains to
    # contains at the door.
    _st, _dt = run_command_check(
        {"cmd": ["python3", "-c", "print('qa-ok')"],
         "expect_contains": "qa-ok"})
    assert _st == "pass", (_st, _dt)
    _st, _dt = run_command_check(
        {"cmd": ["python3", "-c", "print('other')"],
         "expect_contains": "qa-ok"})
    assert _st == "fail", (_st, _dt)
    _nid = add_check(cur, tag, "alias-cmd", "expect_contains alias",
                     "command",
                     {"cmd": ["python3", "-c", "print('qa-ok')"],
                      "expect_contains": "qa-ok"}, 0)
    cur.execute("SELECT spec FROM successbrian_os.pm_project_checks "
                "WHERE id=%s", (_nid,))
    _nspec = cur.fetchone()["spec"]
    assert _nspec.get("contains") == "qa-ok" \
        and "expect_contains" not in _nspec, _nspec
    print("PASS expect_contains enforced by runner and normalized "
          "to contains at the door (2026-12-17)")
    # Failure budget (Fix 5): three consecutive machinery-class
    # terminal failures + an open repair step = no new filing.
    bid = add_check(cur, tag, "blocked-judge", "budget-blocked judge",
                    "judgment",
                    {"instruction": "Judge the thing.",
                     "output_keys": ["verdict", "evidence"]}, 0)
    cur.execute("SELECT * FROM successbrian_os.pm_project_checks "
                "WHERE id=%s", (bid,))
    bcheck = dict(cur.fetchone())
    for _ in range(3):
        record_run(cur, bid, "fail",
                   {"result": {"why": "missing output keys: "
                                      "['verdict']"}})
    on_fail(cur, bcheck, {"why": "missing output keys: ['verdict']"})
    c.commit()
    bstatus, _bdetail = run_judgment_check(
        bcheck, {"instruction": "Judge the thing.",
                 "output_keys": ["verdict", "evidence"]})
    assert bstatus == "blocked", bstatus
    cur.execute(
        "SELECT count(*) AS n FROM successbrian_os.pm_steps "
        "WHERE step_key LIKE %s", (f"qa-{tag}-blocked-judge-%",))
    assert cur.fetchone()["n"] == 0, "budget-blocked check filed a step"
    print("PASS machinery failure budget blocks re-filing at 3, "
          "repair step standing (Fix 5)")
    # 2026-12-09 (judge hardening): add_check refuses a non-list
    # output_keys at the same door as the missing instruction.
    try:
        add_check(cur, tag, "bad-keys", "string output_keys judge",
                  "judgment", {"instruction": "Judge the thing.",
                               "output_keys": "verdict"}, 0)
        raise AssertionError(
            "add_check accepted a string output_keys spec")
    except ValueError:
        print("PASS add_check refuses a non-list output_keys "
              "(permanent class kept out at the door)")
    # Permanent cause (2026-12-09): ONE needs_payload terminal
    # failure with the repair step standing blocks re-filing —
    # the transient cap of 3 does not apply to definition errors.
    pid = add_check(cur, tag, "perm-judge", "permanent-failure judge",
                    "judgment",
                    {"instruction": "Judge the thing.",
                     "output_keys": ["verdict", "evidence"]}, 0)
    cur.execute("SELECT * FROM successbrian_os.pm_project_checks "
                "WHERE id=%s", (pid,))
    pcheck = dict(cur.fetchone())
    record_run(cur, pid, "fail",
               {"result": {"why": "judgment step needs "
                                  "payload.instruction and "
                                  "payload.output_keys",
                           "cause": "needs_payload",
                           "permanent": True}})
    on_fail(cur, pcheck, {"why": "needs payload"})
    c.commit()
    pstatus, _pdetail = run_judgment_check(
        pcheck, {"instruction": "Judge the thing.",
                 "output_keys": ["verdict", "evidence"]})
    assert pstatus == "blocked", pstatus
    cur.execute(
        "SELECT count(*) AS n FROM successbrian_os.pm_steps "
        "WHERE step_key LIKE %s", (f"qa-{tag}-perm-judge-%",))
    assert cur.fetchone()["n"] == 0, "permanent-cause check re-filed"
    print("PASS permanent cause blocks re-filing at ONE failure, "
          "repair step standing (never-retry class)")
    # Unknown verdict (2026-12-09): a done step whose judge
    # answered unknown+evidence collects as 'unknown' — no repair
    # step filed, last_status records the unknown verdict.
    uid = add_check(cur, tag, "unknown-judge", "unknown-verdict judge",
                    "judgment",
                    {"instruction": "Judge the thing.",
                     "output_keys": ["verdict", "evidence"]}, 0)
    cur.execute("SELECT * FROM successbrian_os.pm_project_checks "
                "WHERE id=%s", (uid,))
    ucheck = dict(cur.fetchone())
    c.commit()
    ustatus, udetail = run_judgment_check(
        ucheck, {"instruction": "Judge the thing.",
                 "output_keys": ["verdict", "evidence"]})
    assert ustatus == "queued", ustatus
    c2 = dict_conn()
    cur2 = c2.cursor()
    pm_core.finish(cur2, udetail["filed_step"], "done",
                   {"parsed": {"verdict": "unknown",
                               "evidence": "no records exist "
                                           "either way"},
                    "outcome": "unknown"})
    c2.commit()
    c2.close()
    ustatus, _udetail = run_judgment_check(
        ucheck, {"instruction": "Judge the thing.",
                 "output_keys": ["verdict", "evidence"]})
    assert ustatus == "unknown", ustatus
    cur.execute("SELECT 1 FROM successbrian_os.pm_steps "
                "WHERE step_key=%s", (f"qa-fail-{tag}-unknown-judge",))
    assert cur.fetchone() is None, \
        "unknown verdict filed a repair step"
    cur.execute("SELECT last_status FROM "
                "successbrian_os.pm_project_checks WHERE id=%s",
                (uid,))
    assert cur.fetchone()["last_status"] == "unknown"
    print("PASS unknown verdict collects as 'unknown' — done, no "
          "repair step, no machinery failure")
    ev = gather_evidence({"evidence_cmd":
                          ["python3", "-c", "print('ev-ok')"]})
    assert "ev-ok" in ev and "LIVE EVIDENCE" in ev, ev
    ev = gather_evidence({"evidence_sql": "select 42 as answer"})
    assert "42" in ev, ev
    ev = gather_evidence({"evidence_sql": "delete from x"})
    assert "UNAVAILABLE" in ev, ev
    assert gather_evidence({}) == ""
    print("PASS live-evidence gathering (cmd, sql, refusal, absent)")
    cur.execute(
        """DELETE FROM successbrian_os.pm_project_qa_runs
            WHERE check_id IN (SELECT id FROM
              successbrian_os.pm_project_checks WHERE project_key=%s)""",
        (tag,))
    cur.execute("DELETE FROM successbrian_os.pm_project_checks "
                "WHERE project_key=%s", (tag,))
    cur.execute("DELETE FROM successbrian_os.pm_projects "
                "WHERE project_key=%s", (tag,))
    cur.execute("DELETE FROM successbrian_os.pm_steps WHERE step_key LIKE %s",
                (f"qa-fail-{tag}-%",))
    cur.execute("DELETE FROM successbrian_os.pm_steps WHERE step_key LIKE %s",
                (f"qa-{tag}-%",))
    cur.execute("DELETE FROM successbrian_os.pm_decisions "
                "WHERE decision LIKE %s", (f"%{tag}%",))
    c.commit()
    c.close()
    print("PASS cleanup — project QA selftest green")


def check_last_status_terminal():
    """B27 probe: last_status must be the last TERMINAL verdict
    ('unknown' counts as terminal since 2026-12-09 — it is a judged
    verdict in the house enum). Prints
    LAST_STATUS_TERMINAL_OK when no check hides a terminal fail behind
    a non-fail last_status (the 'queued' stamp did exactly this to
    check 502 on 2026-11-23); exits 1 with the offending ids otherwise.
    Disabled checks are retired, never live: their last_status is
    cleared on disable (e.g. 668/669, v4pro removal 2026-12-06), so
    only enabled checks are policed here."""
    c = dict_conn()
    cur = c.cursor()
    cur.execute(
        """SELECT c.id FROM successbrian_os.pm_project_checks c
            WHERE c.enabled
              AND c.last_status IS DISTINCT FROM 'fail'
              AND EXISTS (SELECT 1 FROM successbrian_os.pm_project_qa_runs r
                           WHERE r.check_id = c.id
                             AND r.status IN ('pass', 'fail', 'unknown')
                             AND r.ran_at = (SELECT max(ran_at)
                                               FROM successbrian_os.pm_project_qa_runs
                                              WHERE check_id = c.id
                                                AND status IN ('pass', 'fail',
                                                             'unknown'))
                             AND r.status = 'fail')""")
    bad = [r["id"] if isinstance(r, dict) else r[0]
           for r in cur.fetchall()]
    c.close()
    if bad:
        print("LAST_STATUS_TERMINAL_FAIL: checks hiding a terminal fail: %s"
              % bad)
        return 1
    print("LAST_STATUS_TERMINAL_OK: 0 checks hide a terminal fail")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="SBOS project registry + QA")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    rg = sub.add_parser("register")
    rg.add_argument("--key", required=True)
    rg.add_argument("--title", required=True)
    rg.add_argument("--requested-by")
    rg.add_argument("--owner")
    rg.add_argument("--description")
    rg.add_argument("--registrar", default="spencer")
    ac = sub.add_parser("add-check")
    ac.add_argument("--project", required=True)
    ac.add_argument("--key", required=True)
    ac.add_argument("--title", required=True)
    ac.add_argument("--type", required=True,
                    choices=["command", "http", "judgment"])
    ac.add_argument("--interval-min", type=int, default=1440)
    ac.add_argument("--spec", required=True, help="JSON spec for the check")
    sub.add_parser("check-last-status-terminal")
    sub.add_parser("run-due")
    sub.add_parser("list")
    sub.add_parser("selftest")
    args = ap.parse_args(argv)
    if args.cmd == "selftest":
        selftest()
        return 0
    if args.cmd == "check-last-status-terminal":
        return check_last_status_terminal()
    if args.cmd == "run-due":
        run_due()
        return 0
    c = dict_conn()
    cur = c.cursor()
    ensure_schema(cur)
    if args.cmd == "init":
        print("project registry schema ready")
    elif args.cmd == "register":
        register_project(cur, args.key, args.title, args.requested_by,
                         args.owner, args.description, args.registrar)
        print(f"registered project {args.key}")
    elif args.cmd == "add-check":
        try:
            cid = add_check(cur, args.project, args.key, args.title,
                            args.type, json.loads(args.spec),
                            args.interval_min * 60)
        except ValueError as e:
            c.rollback()
            c.close()
            print(f"refused: {e}")
            return 1
        print(f"check {cid} added to {args.project}")
    elif args.cmd == "list":
        cur.execute(
            """SELECT p.project_key, p.title, p.status, c.check_key,
                      c.check_type, c.last_status, c.next_due_at
                 FROM successbrian_os.pm_projects p
                 LEFT JOIN successbrian_os.pm_project_checks c
                   ON c.project_key = p.project_key
                ORDER BY p.project_key, c.check_key""")
        for r in cur.fetchall():
            print(f"{r['project_key']} [{r['status']}] {r['title']} :: "
                  f"{r['check_key'] or '-'} {r['check_type'] or ''} "
                  f"last={r['last_status'] or '-'}")
    c.commit()
    c.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
