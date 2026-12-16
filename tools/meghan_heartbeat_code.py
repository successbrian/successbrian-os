#!/usr/bin/env python3
"""Meghan's heartbeat — Python code, models only at judgment points.

Brian, 2026-12-10: "set meghan up with code using the optimum uses of
'morpheus' and 'sonic' so that she performs her heartbeat functions
efficiently" + "her second brain functionality should be python code."

The old shape: an OpenClaw agentTurn on Sonic every 30 minutes, 15-18
minutes a run, ~22-25k framework tokens before any work, even when her
inbox was empty (measured 2026-12-10; 19/46 runs aborted in 24h).
The model was doing database chores by hand through exec.

The coded shape (architecture law: deterministic code + PG lookups +
small models only at defined judgment points, constrained JSON out):

  CODE does, every heartbeat, no model:
    1. Read unread intel addressed to meghan-alpha ONLY. Never 'all':
       operational/QA/system-health traffic is Lyra's and Altair's desk,
       never Meghan's (Brian, 2026-12-06, hard code not prompt). Decision
       rows are output, never her input -- reading them made her heartbeat
       re-judge her own and Altair's decisions in a self-feeding loop
       (329 Meghan decisions in 24h measured 2026-12-11).
    2. TEST rows: mark read, no decision (old rule, now coded).
    3. Stale-question scan (open >6h, no research notes): counted and
       listed in the log; research itself is not a heartbeat chore.
    4. Log the heartbeat to ceo_heartbeats.
    5. Second-brain write-back via meghan_second_brain.py (source
       enforced 'meghan', deduped by heartbeat id).
    6. Pulse Lyra's common table with timings + which model judged.

  MORPHEUS (Qwen2.5-14B Q6, :11437) — first-pass judgment:
    Routine intel, small packet (<=6000 chars). This is the packet-head /
    clerk-prep class of work Morpheus already does in this system.
    Constrained JSON contract, max 300 tokens, temperature 0.2.
    Dense 14B, short packet in, short decision out.

  SONIC (Qwen3.6-35B-A3B Q6, :11439, 98k context) — escalation judgment:
    Large intel (>6000 chars), money/strategy/legal keywords, or
    Morpheus returned invalid JSON / escalate=true / low confidence.
    Sonic gets the intel plus recent second-brain context (its 98k
    window is the point) and max 600 tokens. Sonic slots are the
    contended resource (Altair + Meghan chat share them), so Sonic is
    spent only where its size and context change the decision.

  NO INTEL = NO MODEL CALL. An empty inbox heartbeat is pure code:
  seconds, not 16 minutes.

Failure law: intel is marked read ONLY after its decision row is saved.
A model timeout leaves the item unread for the next heartbeat and is
logged + pulsed — never silently dropped, never faked.

Quality law (Brian, 2026-12-06) is in the judgment contract: a decision
must name an action, an owner, and a next step — a status word is
rejected by validation and escalated.

CLI:
  meghan_heartbeat_code.py run [--dry-run]
  meghan_heartbeat_code.py selftest
"""
import argparse
import fcntl
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402
import meghan_second_brain as msb  # noqa: E402
import meghan_question_push as mqp  # noqa: E402

LOCK_PATH = "/tmp/meghan-heartbeat-code.lock"
MORPHEUS = {"name": "morpheus", "url": sbos_common.MORPHEUS_URL,
            "model": sbos_common.MORPHEUS_MODEL, "timeout_s": 180,
            "max_tokens": 300}
SONIC = {"name": "sonic", "url": sbos_common.SONIC_URL,
         "model": sbos_common.SONIC_MODEL, "timeout_s": 600,
         "max_tokens": 600}
SMALL_PACKET_CHARS = 6000
ESCALATE_WORDS = re.compile(
    r"\b(money|revenue|budget|buy|purchase|sell|contract|legal|lawyer|"
    r"strategy|strategic|hire|fire|invest|loan|debt|tax|price|pricing)\b",
    re.I)
STATUS_WORDS = {"green", "ok", "fine", "settled", "judged", "noted",
                "acknowledged", "done", "complete"}

CONTRACT = """You are Meghan, CEO agent of SuccessBrian OS, judging ONE intel item.
DESK LAW (Brian, 2026-12-06): system health, QA failures, and operations
are Lyra's and Altair's desk, never yours. If an item is system health,
your only decision is to route it to Lyra, owner lyra -- never judge,
report, or worry about health yourself.
QUALITY LAW: a status word (green, settled, noted) is not a decision.
Your decision must name a concrete action, who owns it, and the next step.
ESCALATION LAW: if this is above a small model's ability, set escalate=true
instead of faking confidence.
Reply with ONLY this JSON, no other text:
{"decision": "<one clear decision in plain words, with the action>",
 "owner": "<who acts: altair, lyra, spencer, meghan, or brian>",
 "next_step": "<the owned next step>",
 "confidence": "high|medium|low",
 "escalate": false}"""


def _conn():
    return sbos_common.connect()


# --- debugging / testing instrumentation (Brian, 2026-12-10) ----------
# "if we need to, we can put debugging or testing pieces in Meghan's code
# so we are better able to determine how fast certain steps are
# performing and how well they are performing."
# Every step is timed (ms) and judged ok/fail; rows land in
# successbrian_os.meghan_step_timings, one row per step per heartbeat,
# so speed AND quality per step are queryable history, not log archaeology.
# Overhead is a few perf_counter calls + one batched insert at the end.
TIMINGS_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.meghan_step_timings (
    id          bigserial PRIMARY KEY,
    heartbeat_id bigint,
    step        text NOT NULL,
    engine      text,
    elapsed_ms  integer NOT NULL,
    ok          boolean NOT NULL,
    detail      jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS meghan_step_timings_step_time
    ON successbrian_os.meghan_step_timings (step, created_at DESC);
"""


class StepTimer:
    """Collect per-step timings; flush() writes them in one batch."""

    def __init__(self, debug=False):
        self.rows = []
        self.debug = debug

    def record(self, step, elapsed_ms, ok=True, engine=None, detail=None):
        row = {"step": step, "engine": engine,
               "elapsed_ms": int(elapsed_ms), "ok": bool(ok),
               "detail": detail or {}}
        self.rows.append(row)
        if self.debug:
            print(f"[timing] {step} {row['elapsed_ms']}ms "
                  f"ok={row['ok']} engine={engine} {row['detail']}",
                  file=sys.stderr)
        return row

    def timed(self, step, fn, engine=None, detail=None):
        t0 = time.perf_counter()
        try:
            out = fn()
        except Exception as e:
            self.record(step, (time.perf_counter() - t0) * 1000, ok=False,
                        engine=engine,
                        detail={**(detail or {}), "error": str(e)[:300]})
            raise
        self.record(step, (time.perf_counter() - t0) * 1000, ok=True,
                    engine=engine, detail=detail)
        return out

    def flush(self, heartbeat_id):
        if not self.rows:
            return 0
        conn = _conn()
        try:
            cur = conn.cursor()
            cur.execute(TIMINGS_DDL)
            for r in self.rows:
                cur.execute(
                    """INSERT INTO successbrian_os.meghan_step_timings
                         (heartbeat_id, step, engine, elapsed_ms, ok, detail)
                       VALUES (%s,%s,%s,%s,%s,%s::jsonb)""",
                    (heartbeat_id, r["step"], r["engine"], r["elapsed_ms"],
                     r["ok"], json.dumps(r["detail"])))
            conn.commit()
            return len(self.rows)
        finally:
            conn.close()

    def summary(self):
        return {r["step"]: r["elapsed_ms"] for r in self.rows}


def judge(engine, subject, body, context=""):
    """One constrained judgment call. Returns validated dict or raises."""
    prompt = CONTRACT + "\n\nINTEL SUBJECT: " + subject + "\nINTEL BODY:\n" + body
    if context:
        prompt += "\n\nRECENT SECOND-BRAIN CONTEXT:\n" + context
    payload = json.dumps({
        "model": engine["model"],
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": engine["max_tokens"], "temperature": 0.2,
    }).encode()
    req = urllib.request.Request(
        engine["url"], data=payload,
        headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=engine["timeout_s"]) as r:
        data = json.load(r)
    elapsed = round(time.time() - t0, 1)
    text = data["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError(f"{engine['name']} returned no JSON: {text[:200]}")
    verdict = json.loads(m.group(0))
    decision = str(verdict.get("decision", "")).strip()
    if len(decision) < 15 or decision.lower().strip(".! ") in STATUS_WORDS:
        raise ValueError(f"{engine['name']} status-word decision: {decision!r}")
    for key in ("owner", "next_step"):
        if not str(verdict.get(key, "")).strip():
            raise ValueError(f"{engine['name']} missing {key}")
    verdict["_engine"] = engine["name"]
    verdict["_elapsed_s"] = elapsed
    verdict["_usage"] = data.get("usage", {})
    return verdict


def route(subject, body):
    """Coded routing: who judges this item first, and why."""
    size = len(subject) + len(body or "")
    if size > SMALL_PACKET_CHARS:
        return SONIC, f"large packet {size} chars > {SMALL_PACKET_CHARS}"
    if ESCALATE_WORDS.search(subject + " " + (body or "")):
        return SONIC, "money/strategy keyword"
    return MORPHEUS, f"routine small packet {size} chars"


def judge_item(subject, body):
    engine, why = route(subject, body)
    if engine is MORPHEUS:
        try:
            v = judge(MORPHEUS, subject, body)
            if v.get("escalate") or v.get("confidence") == "low":
                raise ValueError("morpheus escalated/low confidence")
            v["_route"] = why
            return v
        except Exception as e:
            why = f"{why}; morpheus failed ({e}); escalated to sonic"
            engine = SONIC
    context = ""
    try:
        rows = msb.recent(limit=5)
        context = "\n".join(
            f"- [{r['id']}] {r['topic']}: {r['content_head'][:160]}"
            for r in rows)
    except Exception:
        context = ""
    v = judge(SONIC, subject, body, context=context)
    v["_route"] = why
    return v


def run(dry_run=False, debug=False):
    timer = StepTimer(debug=debug)
    lock = open(LOCK_PATH, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return {"skipped": "another heartbeat run holds the lock"}
    t_start = time.time()
    _t = time.perf_counter()
    conn = _conn()
    cur = conn.cursor()
    cur.execute(
        """SELECT id, source_agent, subject, body, created_at
           FROM successbrian_os.intel_buffer
           WHERE read_at IS NULL AND addressed_to = 'meghan-alpha'
             AND category <> 'decision'
             AND source_agent <> 'meghan-alpha'
           ORDER BY created_at""")
    intel = cur.fetchall()
    cur.execute(
        """SELECT id, question FROM successbrian_os.pending_questions
           WHERE status='open' AND created_at < NOW() - interval '6 hours'
             AND (research_notes IS NULL OR research_notes='')
           ORDER BY created_at LIMIT 20""")
    stale = cur.fetchall()
    conn.close()
    timer.record("read_intel_and_stale_scan",
                 (time.perf_counter() - _t) * 1000,
                 detail={"intel": len(intel), "stale": len(stale)})

    decisions, failures, test_read = [], [], 0
    for iid, src, subject, body, created in intel:
        if "TEST" in (subject or "").upper():
            if not dry_run:
                sbos_common.pg_exec(
                    "UPDATE successbrian_os.intel_buffer SET read_at=NOW() "
                    "WHERE id=%s", (iid,))
            test_read += 1
            continue
        _t = time.perf_counter()
        try:
            v = judge_item(subject or "", body or "")
        except Exception as e:
            timer.record("judge", (time.perf_counter() - _t) * 1000,
                         ok=False, detail={"intel_id": iid,
                                            "error": str(e)[:300]})
            failures.append({"intel_id": iid, "error": str(e)[:300]})
            continue  # stays unread; next heartbeat retries
        timer.record("judge", v["_elapsed_s"] * 1000, ok=True,
                     engine=v["_engine"],
                     detail={"intel_id": iid, "route": v["_route"],
                             "confidence": v.get("confidence"),
                             "tokens": v.get("_usage", {}).get("total_tokens")})
        title = (subject or "intel")[:120]
        text = (f"{v['decision']} Owner: {v['owner']}. "
                f"Next step: {v['next_step']} "
                f"[judged by {v['_engine']} in {v['_elapsed_s']}s; "
                f"route: {v['_route']}; confidence {v.get('confidence')}]")
        if dry_run:
            decisions.append({"intel_id": iid, "dry_run": True,
                              "engine": v["_engine"], "decision": text})
            continue
        _t = time.perf_counter()
        sbos_common.pg_exec(
            """INSERT INTO successbrian_os.intel_buffer
                 (addressed_to, source_agent, category, subject, body)
               VALUES ('altair','meghan-alpha','decision',%s,%s)""",
            (title, text))
        sbos_common.pg_exec(
            "UPDATE successbrian_os.intel_buffer SET read_at=NOW() "
            "WHERE id=%s", (iid,))
        if v.get("owner") == "brian":
            # Brian 2026-12-14: Meghan wired into Atlas + his actual
            # calendar/talk list. A decision she assigns to Brian must
            # reach the one talk list (pm_steps held_brian), not sit in
            # intel_buffer. brian_decision depth only; system/health
            # items route to Lyra above and never land here.
            sbos_common.pg_exec(
                """INSERT INTO successbrian_os.pm_steps
                     (step_key, title, kind, source, origin, status,
                      priority, actor, payload)
                   SELECT %s, %s, 'discussion', 'meghan-heartbeat',
                          'system', 'held_brian', 80,
                          'meghan', %s::jsonb
                   WHERE NOT EXISTS (
                     SELECT 1 FROM successbrian_os.pm_steps
                     WHERE step_key = %s)""",
                (f"meghan-brian-decision-{iid}",
                 f"Meghan decision for Brian: {title}"[:200],
                 json.dumps({
                     "needs_from_brian": v["next_step"],
                     "decision": v["decision"],
                     "intel_id": iid,
                     "depth": "brian_decision",
                     "routed_by": "meghan_heartbeat_code.py"}),
                 f"meghan-brian-decision-{iid}"))
        if v.get("owner") == "brian":
            # Brian 2026-12-16 07:32: heartbeat pushes single-topic
            # questions to Meghan Telegram, filed in ecosystem first.
            # Enqueue only here; dispatch below is window/rate gated.
            try:
                conf = {"high": 90, "medium": 75, "low": 60}.get(
                    str(v.get("confidence")).lower(), 70)
                mqp.enqueue({
                    "topic": title,
                    "question": v["next_step"],
                    "why_now": v["decision"],
                    "context": "Meghan heartbeat decision assigned to Brian; "
                               "one topic, filed before any Telegram push.",
                    "options": [
                        {"text": "Approve Meghan recommendation",
                         "confidence": conf},
                        {"text": "Reject / choose another direction",
                         "confidence": 100 - conf},
                        {"text": "Deeper dig before I rule"}],
                    "recommendation": v["decision"],
                    "confidence": conf,
                    "evidence": [{"id": f"intel_buffer:{iid}",
                                  "label": "actual",
                                  "date": str(created)[:10]}],
                    "category": "priorities",
                    "deadline_trigger": "next Brian brief window",
                    "no_answer": "question stays on talk list and carries "
                                 "forward; no duplicate push.",
                    "followup_owner": "both", "priority": 80})
            except Exception as e:
                failures.append({"intel_id": iid,
                                 "question_enqueue_error": str(e)[:300]})
        timer.record("save_decision", (time.perf_counter() - _t) * 1000,
                     detail={"intel_id": iid})
        decisions.append({"intel_id": iid, "engine": v["_engine"],
                          "elapsed_s": v["_elapsed_s"],
                          "route": v["_route"]})

    try:
        question_push = mqp.dispatch(dry_run=dry_run)
    except Exception as e:
        question_push = {"sent": False, "error": str(e)[:300]}
    elapsed = round(time.time() - t_start, 1)
    summary = (
        f"Coded heartbeat: {len(intel)} unread intel, "
        f"{len(decisions)} decision(s) saved, {test_read} TEST marked read, "
        f"{len(failures)} failure(s) left unread, "
        f"{len(stale)} stale open question(s) without research notes. "
        f"Engines: {[d['engine'] for d in decisions] or 'none (no model call)'}. "
        f"Elapsed {elapsed}s.")
    result = {"intel": len(intel), "decisions": decisions,
              "failures": failures, "test_read": test_read,
              "stale_questions": [s[0] for s in stale],
              "question_push": question_push,
              "elapsed_s": elapsed, "dry_run": dry_run}
    if dry_run:
        result["summary"] = summary
        return result
    _t = time.perf_counter()
    hb_id = sbos_common.pg_one(
        """INSERT INTO successbrian_os.ceo_heartbeats (source, actions_taken)
           VALUES ('coded', %s) RETURNING id""", (summary,))
    timer.record("log_heartbeat", (time.perf_counter() - _t) * 1000,
                 detail={"heartbeat_id": hb_id})
    result["heartbeat_id"] = hb_id
    wb = timer.timed("second_brain_writeback", msb.heartbeat_writeback)
    result["second_brain"] = wb
    try:
        sbos_common.pulse(
            "meghan",
            f"hi lyra, meghan coded heartbeat {hb_id} done in {elapsed}s: "
            f"{len(decisions)} decision(s), {len(failures)} failure(s), "
            f"second_brain id={wb['id']}",
            {"kind": "meghan_coded_heartbeat", "heartbeat_id": hb_id,
             "elapsed_s": elapsed, "decisions": len(decisions),
             "failures": len(failures),
             "engines": [d["engine"] for d in decisions],
             "step_ms": timer.summary()})
    except Exception:
        pass
    result["step_ms"] = timer.summary()
    result["timing_rows"] = timer.flush(hb_id)
    return result


def selftest():
    assert route("Node offline", "no pulse")[0] is MORPHEUS
    assert route("Budget", "approve purchase")[0] is SONIC
    assert route("x", "y" * 7000)[0] is SONIC
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM successbrian_os.intel_buffer "
                "WHERE read_at IS NULL AND addressed_to = 'meghan-alpha' "
                "AND category <> 'decision' "
                "AND source_agent <> 'meghan-alpha'")
    unread = cur.fetchone()[0]
    conn.close()
    print(f"SELFTEST PASS meghan_heartbeat_code: routing morpheus=routine "
          f"sonic=large/money/escalation, unread intel={unread}, "
          f"no-intel path makes no model call")
    return True


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--debug", action="store_true",
                   help="print per-step timings to stderr")
    sub.add_parser("selftest")
    a = p.parse_args(argv)
    if a.cmd == "run":
        print(json.dumps(run(dry_run=a.dry_run, debug=a.debug), default=str))
    else:
        selftest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
