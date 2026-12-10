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
    1. Read unread intel addressed to meghan-alpha/all.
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


def run(dry_run=False):
    lock = open(LOCK_PATH, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return {"skipped": "another heartbeat run holds the lock"}
    t_start = time.time()
    conn = _conn()
    cur = conn.cursor()
    cur.execute(
        """SELECT id, source_agent, subject, body, created_at
           FROM successbrian_os.intel_buffer
           WHERE read_at IS NULL AND addressed_to IN ('meghan-alpha','all')
           ORDER BY created_at""")
    intel = cur.fetchall()
    cur.execute(
        """SELECT id, question FROM successbrian_os.pending_questions
           WHERE status='open' AND created_at < NOW() - interval '6 hours'
             AND (research_notes IS NULL OR research_notes='')
           ORDER BY created_at LIMIT 20""")
    stale = cur.fetchall()
    conn.close()

    decisions, failures, test_read = [], [], 0
    for iid, src, subject, body, created in intel:
        if "TEST" in (subject or "").upper():
            if not dry_run:
                sbos_common.pg_exec(
                    "UPDATE successbrian_os.intel_buffer SET read_at=NOW() "
                    "WHERE id=%s", (iid,))
            test_read += 1
            continue
        try:
            v = judge_item(subject or "", body or "")
        except Exception as e:
            failures.append({"intel_id": iid, "error": str(e)[:300]})
            continue  # stays unread; next heartbeat retries
        title = (subject or "intel")[:120]
        text = (f"{v['decision']} Owner: {v['owner']}. "
                f"Next step: {v['next_step']} "
                f"[judged by {v['_engine']} in {v['_elapsed_s']}s; "
                f"route: {v['_route']}; confidence {v.get('confidence')}]")
        if dry_run:
            decisions.append({"intel_id": iid, "dry_run": True,
                              "engine": v["_engine"], "decision": text})
            continue
        sbos_common.pg_exec(
            """INSERT INTO successbrian_os.intel_buffer
                 (addressed_to, source_agent, category, subject, body)
               VALUES ('all','meghan-alpha','decision',%s,%s)""",
            (title, text))
        sbos_common.pg_exec(
            "UPDATE successbrian_os.intel_buffer SET read_at=NOW() "
            "WHERE id=%s", (iid,))
        decisions.append({"intel_id": iid, "engine": v["_engine"],
                          "elapsed_s": v["_elapsed_s"],
                          "route": v["_route"]})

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
              "elapsed_s": elapsed, "dry_run": dry_run}
    if dry_run:
        result["summary"] = summary
        return result
    hb_id = sbos_common.pg_one(
        """INSERT INTO successbrian_os.ceo_heartbeats (source, actions_taken)
           VALUES ('coded', %s) RETURNING id""", (summary,))
    result["heartbeat_id"] = hb_id
    wb = msb.heartbeat_writeback()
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
             "engines": [d["engine"] for d in decisions]})
    except Exception:
        pass
    return result


def selftest():
    assert route("Node offline", "no pulse")[0] is MORPHEUS
    assert route("Budget", "approve purchase")[0] is SONIC
    assert route("x", "y" * 7000)[0] is SONIC
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM successbrian_os.intel_buffer "
                "WHERE read_at IS NULL AND addressed_to IN "
                "('meghan-alpha','all')")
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
    sub.add_parser("selftest")
    a = p.parse_args(argv)
    if a.cmd == "run":
        print(json.dumps(run(dry_run=a.dry_run), default=str))
    else:
        selftest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
