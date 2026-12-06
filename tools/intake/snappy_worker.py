#!/usr/bin/env python3
"""snappy_worker.py — the follow-up worker for Snappy Intake.

One-shot pass, run by the snappy-followup.timer systemd user unit
(every minute). Deterministic clerk-style worker (no LLM of its own
except the Sonic plan call, which is the agent's seat doing the
planning):

  PLAN    intakes with status 'new' (owner 'worker' — the RoadChat and
          Meghan surfaces): claim, ask Sonic (:11439) for a step plan
          routed per the task-delegation protocol, write the steps as
          real jobs — penny/morpheus/sonic queues via sbos_common,
          Einstein as a bus REAP packet at bus priority 5 (the intake
          pipeline lane) — and register every job against the intake.
  FOLLOW  intakes 'working': poll their jobs; when every job is
          terminal, assemble the result, mark the intake 'ready',
          close the PM task, and leave an intel note in the second
          brain so the owning agent sees it in its own records too.
  DELIVER intakes 'ready' on the Meghan Telegram surface: hand the
          assembled result to Meghan through the OpenClaw hooks
          endpoint (snappy-followup mapping) so she delivers it to
          Brian in her Telegram thread. RoadChat surfaces poll for
          their own deliveries through the intake shim instead.

Hermes-surface intakes (owner 'hermes-planner') are planned and
delivered by Altair's in-session planner through the gateway's native
completion path; this worker only keeps their common-core record —
it never double-delivers them.
"""

import json
import sys
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
sys.path.insert(0, "/home/successbrian/successbrian-os/tools/intake")
import sbos_common as S  # noqa: E402
import snappy_core as C  # noqa: E402

SONIC_URL = "http://127.0.0.1:11439/v1/chat/completions"
SONIC_MODEL = "qwen-a3b"
OPENCLAW_JSON = "/home/successbrian/.openclaw/openclaw.json"
REAP_WAIT_SECONDS = 600  # verdicts that lag past this don't block

PLANNER_SYSTEM = """You are the background planner for {agent} in \
SuccessBrian OS, working a Snappy Intake from Brian. Decompose the \
request into at most 8 concrete, independently runnable steps. Route \
each step by the task-delegation protocol: "penny" or "morpheus" for \
bounded work that fits a 32K context; "sonic" for work needing ~65K \
of context, synthesis, or integration; "einstein" ONLY for a judgment \
or deep-verification call, with a short self-contained prompt (it is \
answered from a small packet). No huddles, no asking Brian questions \
inside steps — steps do work. Output ONLY a JSON object, no prose: \
{{"steps": [{{"tier": "penny|morpheus|sonic|einstein", \
"title": "short title", "prompt": "full self-contained instruction \
for that worker"}}], "note": "one line on the plan"}}"""


def log(msg):
    print(f"[{datetime.now().isoformat(timespec='seconds')}] "
          f"snappy-worker: {msg}", flush=True)


def sonic_plan(agent, text):
    body = json.dumps({
        "model": SONIC_MODEL,
        "messages": [
            {"role": "system",
             "content": PLANNER_SYSTEM.format(agent=agent)},
            {"role": "user", "content": text}],
        "temperature": 0.2, "stream": False}).encode()
    req = urllib.request.Request(
        SONIC_URL, data=body,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read().decode())
    content = data["choices"][0]["message"]["content"] or ""
    start, end = content.find("{"), content.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("planner returned no JSON object")
    plan = json.loads(content[start:end + 1])
    steps = [s for s in plan.get("steps", [])
             if s.get("tier") in ("penny", "morpheus", "sonic",
                                  "einstein")
             and s.get("prompt")][:8]
    if not steps:
        raise ValueError("planner returned no usable steps")
    return {"steps": steps, "note": plan.get("note", "")}


def enqueue_step(agent, intake_id, idx, step):
    tier, title = step["tier"], step.get("title") or f"step {idx + 1}"
    prompt = step["prompt"]
    payload = {"prompt": prompt, "intake_id": intake_id}
    ref = f"snappy:{intake_id}"
    if tier == "penny":
        jid = S.penny_enqueue(agent, "snappy-step", title,
                              payload=payload, source_ref=ref)
        C.register_job(intake_id, "penny", jid, kind=title)
    elif tier == "morpheus":
        jid = S.morpheus_enqueue(agent, "snappy-step", title,
                                 payload=payload, source_ref=ref)
        C.register_job(intake_id, "morpheus", jid, kind=title)
    elif tier == "sonic":
        jid = S.sonic_enqueue(agent, "snappy-step", title,
                              payload=payload, source_ref=ref)
        C.register_job(intake_id, "sonic", jid, kind=title)
    elif tier == "einstein":
        short = S.budget_prompt(prompt, 450)
        probe = f"snappy-{intake_id[:8]}-{idx}"
        packet = S.build_reap_packet(short, source="snappy-intake",
                                     probe_id=probe,
                                     max_tokens=S.REAP_MAX_TOKENS)
        eid = S.dispatch_reap_packet(packet, source="snappy-intake",
                                     target="gamma", priority=5)
        C.register_job(intake_id, "reap", eid, kind=title,
                       probe_id=probe)
    return tier


def plan_new():
    rows = S.pg_rows(
        "SELECT id, agent, raw_text, pm_task_id FROM "
        "successbrian_os.snappy_intakes "
        "WHERE status = 'new' AND owner = 'worker' "
        "ORDER BY created_at LIMIT 3")
    for iid, agent, text, pm_task_id in rows:
        claimed = S.pg_rows(
            "UPDATE successbrian_os.snappy_intakes "
            "SET status = 'planning', updated_at = NOW() "
            "WHERE id = %s AND status = 'new' RETURNING id", (iid,))
        if not claimed:
            continue
        iid = str(iid)
        try:
            plan = sonic_plan(agent, text)
        except Exception as e:
            log(f"plan failed for {iid}: {e}; single sonic step")
            plan = {"steps": [{"tier": "sonic", "title": "intake work",
                               "prompt": text}], "note": "plan fallback"}
        tiers = []
        for idx, step in enumerate(plan["steps"]):
            try:
                tiers.append(enqueue_step(agent, iid, idx, step))
            except Exception as e:
                log(f"enqueue failed {iid} step {idx}: {e}")
        S.pg_exec(
            "UPDATE successbrian_os.snappy_intakes "
            "SET status = 'working', plan = %s::jsonb, "
            "updated_at = NOW() WHERE id = %s",
            (json.dumps(plan), iid))
        if pm_task_id:
            S.pg_exec(
                "UPDATE successbrian_os.tasks SET task_notes = %s "
                "WHERE id = %s",
                (f"snappy plan: {plan.get('note', '')} "
                 f"steps: {', '.join(tiers)}", pm_task_id))
        log(f"planned {iid}: {len(tiers)} steps {tiers}")


def jobs_terminal(intake_id):
    states = C.job_states(intake_id)
    if not states:
        return False, states
    now = datetime.now(timezone.utc)
    for st in states:
        if st["status"] in C.TERMINAL:
            continue
        if st["engine"] == "reap":
            row = S.pg_rows(
                "SELECT created_at FROM "
                "successbrian_os.snappy_intake_jobs "
                "WHERE intake_id = %s AND engine = 'reap' "
                "AND job_id = %s", (intake_id, st["job_id"]))
            if row and (now - row[0][0]).total_seconds() \
                    > REAP_WAIT_SECONDS:
                st["status"] = "done"
                st["result"] = (st["result"]
                                or "Einstein packet dispatched; "
                                   "verdict still pending at assembly.")
                continue
        return False, states
    return True, states


def follow_up():
    rows = S.pg_rows(
        "SELECT id, pm_task_id FROM successbrian_os.snappy_intakes "
        "WHERE status = 'working' ORDER BY created_at LIMIT 10")
    for iid, pm_task_id in rows:
        done, _ = jobs_terminal(str(iid))
        if not done:
            continue
        result = C.assemble(str(iid))
        S.pg_exec(
            "UPDATE successbrian_os.snappy_intakes "
            "SET status = 'ready', result_text = %s, ready_at = NOW(), "
            "updated_at = NOW() WHERE id = %s", (result, iid))
        if pm_task_id:
            S.pg_exec(
                "UPDATE successbrian_os.tasks "
                "SET status = 'completed', completion_summary = %s "
                "WHERE id = %s", (result[:2000], pm_task_id))
        try:
            import subprocess
            subprocess.run(
                ["python3", C.INTAKE_HELPER, "intel",
                 "--topic", f"Snappy follow-up {str(iid)[:8]}",
                 "--content", result[:1500]],
                timeout=10, capture_output=True, text=True)
        except Exception:
            pass
        log(f"ready {iid}")


def deliver_meghan():
    rows = S.pg_rows(
        "SELECT id, result_text FROM successbrian_os.snappy_intakes "
        "WHERE status = 'ready' AND surface = 'telegram-meghan' "
        "ORDER BY created_at LIMIT 3")
    if not rows:
        return
    try:
        cfg = json.load(open(OPENCLAW_JSON))
        token = cfg["hooks"]["token"]
        port = cfg.get("gateway", {}).get("port", 18789)
    except Exception as e:
        log(f"meghan delivery: cannot read openclaw config: {e}")
        return
    for iid, result in rows:
        msg = ("Snappy follow-up delivery. Relay this result to Brian "
               "on Telegram in this thread, short and plain, then the "
               "detail if he asks.\n\n" + (result or ""))
        body = json.dumps({"message": msg}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/hooks/snappy-followup",
            data=body,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {token}"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                ok = r.status == 200
        except Exception as e:
            log(f"meghan delivery {iid} failed: {e}")
            continue
        if ok:
            S.pg_exec(
                "UPDATE successbrian_os.snappy_intakes "
                "SET status = 'delivered', delivered_at = NOW(), "
                "updated_at = NOW() WHERE id = %s", (iid,))
            log(f"delivered to meghan {iid}")


def main():
    C.ensure_tables()
    for phase in (plan_new, follow_up, deliver_meghan):
        try:
            phase()
        except Exception as e:
            log(f"{phase.__name__} error: {e}")


if __name__ == "__main__":
    main()
