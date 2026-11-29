#!/usr/bin/env python3
"""road_gamma_job.py — RoadChat's door to the models on gamma.

Brian's rulings:
- 2026-11-04: RoadChat utilizes gamma when it can speak to it.
- 2026-11-12: RoadChat must be able to get jobs to REAP 150B and to
  ALL models on gamma — and a copy of every job is kept on alpha in
  case gamma is not responding.

How it works (store-and-forward through the record):
  submit  writes the job FIRST into bus.events on alpha
          (source='roadchat', target='gamma'). That row IS the kept
          copy: it exists before gamma ever sees the job, and it
          stays whatever gamma does. Gamma's bus loop claims it when
          gamma is alive; if gamma is down, the job simply waits on
          alpha — nothing is lost, nothing times out into the void.
  status  reads the job's state back from alpha, plus its result
          from successbrian_os.outbox when gamma has answered.
  wait    polls status until done/failed or the timeout passes. A
          timeout is NOT a lost job: it is still queued on alpha and
          a later `status`/`wait` picks the answer up.

Two lanes, one bus (Brian, 2026-11-12): gamma's bus loop claims by
priority DESC, then oldest first (verified 2026-11-04). The FRONT lane
(priority 10) is the RoadChat queue — and Brian widened it the same
day: it is for ALL agents he chats with — Spencer, Altair, Meghan CEO,
and the RoadChat laptops. The rule is the waiting: if Brian is live in
a chat and the work is for that chat, it is a front-lane job, whoever
submits it. Clerk sorting and other background machinery ride the back
lane (priority 5). So REAP always looks at the chat queue first — a
waiting front-lane job is the next job REAP takes — and only works
the clerk queue when no chat job is waiting. The "queues" are the
priority lanes in bus.events; the lane is the priority, and the
source says which chat agent sent the job ('roadchat', 'spencer',
'altair', 'meghan-ceo'). Background jobs from those same names (the
keeper's clerk feeds are source 'spencer') stay at priority 5 — the
lane follows the waiting, not the name.

Inside the chat queue, priority is the FIRST thing looked at (Brian,
2026-11-12): does this need to be done ASAP, or is it something Brian
just wants done whenever?
  --urgency asap     priority 20 — Brian is waiting on this answer
                     right now; it jumps every other chat job too.
  --urgency whenever priority 10 — Brian wants it done, but not now;
                     it still rides ahead of the clerk queue.
                     This is the default.
The submitting agent picks from the chat: Brian blocked on the
answer = asap; anything else = whenever. Brian saying "ASAP" or
"whenever" in the chat overrides the agent's pick.

Above ASAP sits ASAP ASAP (Brian, 2026-11-12): ALL HANDS — every
available node, every available model works the job — and REAP 150B
PLANS the work for the others. The flow:
  1. One priority-30 job goes to REAP: the task plus the roster of
     available models. REAP answers with a one-line plan assigning
     a piece to each model it wants, keeping the hardest piece for
     itself. (One line because gamma's reap handler currently
     returns only REAP's first line; the plan format is built for
     that. The multiline fix is a registered gamma project.)
  2. The pieces go out at priority 30 — gamma engines on the bus,
     alpha's own engines (Sonic :11439, Morpheus :11437, Penny
     :11438) from the alpha side. Multiple Sonic instances on
     gamma, when they exist, are separate workers in the roster.
  3. Pieces come back to alpha; REAP assembles the final answer.
Step 1 is what `submit --urgency asap-asap` does today. Steps 2-3
(the dispatcher + assembly) are the next build step of this tool,
built and tested live; until then the submitting agent reads the
plan with `status` and dispatches the pieces with normal
priority-30 submits. If REAP cannot be reached, ASAP ASAP degrades
to plain ASAP on the strongest engine that answers — never to
nothing.

Engines (event types on the bus):
  reap     -> reap_infer      LIVE (proven since 2026-11-10)
  sonic    -> sonic_infer     handler ordered on gamma (SPENCER-NOTE-005);
                              until Meghan registers it, jobs wait on alpha
  morpheus -> morpheus_infer  same
  penny    -> penny_infer     same

Usage:
  road_gamma_job.py submit --engine reap --prompt "..." [--max-tokens 256]
  road_gamma_job.py status --id 184
  road_gamma_job.py wait   --id 184 [--timeout 600]
"""

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from sbos_common import pg_rows, pg_one  # noqa: E402

ENGINES = {
    "reap": ("reap_infer", True),
    "flashnext": ("flashnext_infer", False),
    "sonic": ("sonic_infer", False),
    "morpheus": ("morpheus_infer", False),
    "penny": ("penny_infer", False),
}


URGENCY = {"whenever": 10, "asap": 20, "asap-asap": 30}


def _insert(event_type: str, source: str, payload: dict, priority: int) -> int:
    rows = pg_rows(
        "INSERT INTO bus.events (event_type, source, target, payload, priority) "
        "VALUES (%s, %s, 'gamma', %s::jsonb, %s) RETURNING id",
        (event_type, source, json.dumps(payload), priority),
    )
    return rows[0][0]


def submit(engine: str, prompt: str, max_tokens: int, probe_id: str,
           source: str = "roadchat", urgency: str = "whenever") -> int:
    probe = probe_id or f"roadchat-{engine}"
    payload = {
        "prompt": prompt,
        "max_tokens": max_tokens,
        "thinking": False,
        "probe_id": probe,
    }
    if urgency == "asap-asap":
        # ALL HANDS, REAP PLANS: one priority-30 planning job to REAP.
        roster = ("reap (you, the planner — keep the hardest piece), "
                  "flashnext-gamma (strongest worker, slow — the hardest "
                  "piece after your own), sonic-gamma, sonic-alpha, "
                  "morpheus-gamma, morpheus-alpha, penny-gamma, penny-alpha")
        plan_prompt = (
            "You are the planner for an urgent job. Available models: "
            f"{roster}. Task: {prompt} "
            "Reply with EXACTLY ONE single line, nothing else, in this "
            "shape: PLAN :: <engine>=<very short sub-task> ; "
            "<engine>=<very short sub-task> ; keep=<the piece you will "
            "do yourself> ; assemble=<a few words: how the pieces "
            "combine into the final answer>. Assign pieces only to "
            "models that would genuinely help; leave the rest out. "
            "Keep every sub-task under twelve words."
        )
        p = {
            "prompt": plan_prompt,
            "max_tokens": 300,
            "thinking": False,
            "probe_id": probe,
            "asap_group": probe,
            "role": "plan",
        }
        jid = _insert("reap_infer", source, p, URGENCY[urgency])
        print(f"job {jid} kept on alpha (REAP planning job, ASAP ASAP, "
              f"source={source}, group={probe})")
        print("when it is done, read the plan with `status`, then "
              "dispatch each piece at priority 30 (asap) to its engine")
        return jid
    event_type, live = ENGINES[engine]
    job_id = _insert(event_type, source, payload, URGENCY[urgency])
    print(f"job {job_id} kept on alpha (engine={engine}, event={event_type}, "
          f"source={source}, front lane, urgency={urgency})")
    if not live:
        print("note: this engine's handler is not live on gamma yet — "
              "the job waits safely on alpha until it is.")
    return job_id


def fetch_status(job_id: int):
    row = pg_rows(
        "SELECT id, event_type, status, claimed_by, created_at, completed_at, "
        "last_error FROM bus.events WHERE id = %s",
        (job_id,),
    )
    if not row:
        return None, None
    ev = row[0]
    result = None
    if ev[2] == "done":
        body = pg_one(
            "SELECT body FROM successbrian_os.outbox WHERE source_agent='gamma' "
            "AND message_type='inference_result' "
            "AND body::jsonb->>'event_id' = %s ORDER BY id DESC LIMIT 1",
            (str(job_id),),
        )
        if body:
            try:
                result = json.loads(body).get("result", {}).get("text")
            except Exception:
                result = None
    return ev, result


def print_status(job_id: int) -> str:
    ev, result = fetch_status(job_id)
    if ev is None:
        print(f"job {job_id}: NOT FOUND on alpha")
        return "missing"
    print(f"job {ev[0]} ({ev[1]}): {ev[2]}"
          f"{' by ' + ev[3] if ev[3] else ''}"
          f"{' — error: ' + ev[6] if ev[6] else ''}")
    if result:
        print(f"result: {result}")
    return ev[2]


def wait(job_id: int, timeout: int) -> int:
    start = time.time()
    last = None
    while True:
        ev, result = fetch_status(job_id)
        if ev is None:
            print(f"job {job_id}: NOT FOUND on alpha")
            return 3
        state = ev[2]
        if state != last:
            print(f"job {job_id}: {state}")
            last = state
        if state == "done":
            if result:
                print(f"result: {result}")
            return 0
        if state == "failed":
            print(f"job {job_id} failed: {ev[6]}")
            return 3
        if time.time() - start > timeout:
            print(f"job {job_id} still {state} after {timeout}s — "
                  "the copy is safe on alpha; gamma has not answered yet. "
                  "Run `status` later to collect the result.")
            return 2
        time.sleep(10)


def main():
    ap = argparse.ArgumentParser(description="RoadChat jobs to gamma's models")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("submit")
    s.add_argument("--engine", choices=list(ENGINES), required=True)
    s.add_argument("--prompt", required=True)
    s.add_argument("--max-tokens", type=int, default=256)
    s.add_argument("--probe-id", default=None)
    s.add_argument("--source", default="roadchat",
                   choices=["roadchat", "spencer", "altair", "meghan-ceo"],
                   help="which chat agent is sending (front lane is shared)")
    s.add_argument("--urgency", default="whenever",
                   choices=["asap", "whenever", "asap-asap"],
                   help="asap = Brian is waiting right now (priority 20); "
                        "whenever = get it done, not now (priority 10, default); "
                        "asap-asap = ALL HANDS: REAP plans the work and "
                        "every available model works a piece (priority 30)")
    for name in ("status", "wait"):
        p = sub.add_parser(name)
        p.add_argument("--id", type=int, required=True)
        if name == "wait":
            p.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    if args.cmd == "submit":
        submit(args.engine, args.prompt, args.max_tokens, args.probe_id,
               args.source, args.urgency)
    elif args.cmd == "status":
        print_status(args.id)
    elif args.cmd == "wait":
        sys.exit(wait(args.id, args.timeout))


if __name__ == "__main__":
    main()
