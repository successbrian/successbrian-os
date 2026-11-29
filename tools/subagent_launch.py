#!/usr/bin/env python3
"""
subagent_launch.py — coded subagent dispatcher for Altair (SuccessBrian OS).

WHY (Brian's rulings):
  - 2026-10-26: Altair stays on Sonic for chat; it SPRINGS UP SUBAGENTS on
    other models when available (Penny, Morpheus, Sonic; DeepSeek v4 API
    when funded), or writes tasks to the task queue with a worker.
  - 2026-10-29: Altair's own model is LOCKED to Sonic — one provider, and
    Hermes' native delegation takes a single delegation provider, so it
    cannot choose a tier per task. This dispatcher is the coded way Altair
    spawns a subagent on a CHOSEN tier without touching its own seat:
    Altair runs ONE command; the subagent runs on the named tier's
    llama-server; the job + result live in successbrian_os.subagent_jobs
    and the finish is pulsed to the Lyra table (clerk_checkins).

TIERS (local llama-servers on k11-alpha; probed live, never assumed):
  penny    :11438  model penny    — small / fast pieces
  morpheus :11437  model morpheus — medium pieces
  sonic    :11439  model qwen-a3b — large pieces / fallback
  DeepSeek 150B is RETIRED (2026-10-02) and is never a target.
  DeepSeek v4 API goes through the existing v4pro handoff path
  (chat_work_launch.py), not this tool.

USAGE:
  subagent_launch.py --task "..." [--tier penny|morpheus|sonic|auto]
                     [--size small|medium|large] [--context "..."]
                     [--requested-by altair-chat]
      Background launch (default): inserts the job, starts a detached
      worker, prints the receipt immediately. Altair reports the receipt
      and moves on; results are collected with --result.
  subagent_launch.py --task "..." --run
      Foreground: run the subagent now and print its result.
  subagent_launch.py --status <job-id> | --result <job-id>
  subagent_launch.py --recent [N]
  subagent_launch.py --probe
  subagent_launch.py --worker <job-id>   (internal; detached execution)

Exit codes: 0 ok, 1 usage/tier error, 2 job failed, 3 job not found.
Prints a JSON receipt line and SUBAGENT_OK on successful launch/run
(the project QA check pattern-matches SUBAGENT_OK).
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402

TIERS = {
    "penny":    {"port": 11438, "model": "penny",    "max_tokens": 1200},
    "morpheus": {"port": 11437, "model": "morpheus", "max_tokens": 1600},
    "sonic":    {"port": 11439, "model": "qwen-a3b", "max_tokens": 2400},
}
SIZE_TO_TIER = {"small": "penny", "medium": "morpheus", "large": "sonic"}
# Fallback order when the chosen tier is down or full: try the others in
# this order (never a retired tier, never silently drop the work).
FALLBACK = {
    "penny":    ["penny", "morpheus", "sonic"],
    "morpheus": ["morpheus", "sonic", "penny"],
    "sonic":    ["sonic", "morpheus", "penny"],
}
SYSTEM_PROMPT = (
    "You are a subagent worker inside SuccessBrian OS, spawned by Altair. "
    "Do exactly the task you are given, using only the context provided. "
    "Be concise and factual. Return only the result of the task — no "
    "preamble, no commentary about being a subagent."
)


def probe_tier(tier):
    """Return {'health': bool, 'idle': int|None, 'total': int|None}."""
    port = TIERS[tier]["port"]
    out = {"health": False, "idle": None, "total": None}
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/health")
        with urllib.request.urlopen(req, timeout=5) as r:
            out["health"] = json.loads(r.read().decode()).get("status") == "ok"
    except Exception:
        return out
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/slots")
        with urllib.request.urlopen(req, timeout=5) as r:
            slots = json.loads(r.read().decode())
        if isinstance(slots, list) and slots:
            processing = sum(1 for s in slots if s.get("is_processing"))
            out["total"] = len(slots)
            out["idle"] = len(slots) - processing
    except Exception:
        pass
    return out


def probe_all():
    return {t: probe_tier(t) for t in TIERS}


def choose_tier(requested, size, probes, exact=False):
    """Pick the tier that actually takes the work. Returns (tier, note)."""
    want = requested
    if want == "auto":
        want = SIZE_TO_TIER.get(size or "medium", "morpheus")
    if exact and requested != "auto":
        if probes[want]["health"]:
            busy = probes[want]["idle"] == 0
            return want, ("exact tier requested; tier busy — the server "
                          "queues the call" if busy else "")
        return None, f"exact tier {want} is not healthy"

    for cand in FALLBACK[want]:
        p = probes[cand]
        if p["health"] and (p["idle"] is None or p["idle"] > 0):
            note = "" if cand == want else f"requested {want} unavailable/full; routed to {cand}"
            return cand, note
    # Everything full/down: still do not lose the work — take the wanted
    # tier if it at least answers health (llama-server queues the call),
    # else the first healthy tier, else fail honestly.
    for cand in FALLBACK[want]:
        if probes[cand]["health"]:
            return cand, f"all tiers busy; {cand} accepted while overflowed"
    return None, "no tier healthy"


def ensure_table():
    # CREATE TABLE IF NOT EXISTS races when two launches land together
    # (pg_type unique violation) — tolerate it if the table now exists.
    try:
        _create_table()
    except Exception:
        row = sbos_common.pg_one(
            """SELECT count(*) FROM information_schema.tables
                WHERE table_schema='successbrian_os'
                  AND table_name='subagent_jobs'""")
        if not row:
            raise


def _create_table():
    sbos_common.pg_exec(
        """CREATE TABLE IF NOT EXISTS successbrian_os.subagent_jobs (
             id text PRIMARY KEY,
             created_at timestamptz NOT NULL DEFAULT now(),
             requested_by text NOT NULL DEFAULT 'altair-chat',
             tier text NOT NULL,
             model text,
             task text NOT NULL,
             context text,
             note text,
             status text NOT NULL DEFAULT 'queued',
             result text,
             error text,
             prompt_tokens int,
             completion_tokens int,
             started_at timestamptz,
             finished_at timestamptz
           )""")


def insert_job(tier, task, context, requested_by, note):
    jid = "sub-" + uuid.uuid4().hex[:8]
    sbos_common.pg_exec(
        """INSERT INTO successbrian_os.subagent_jobs
             (id, requested_by, tier, model, task, context, note, status)
           VALUES (%s, %s, %s, %s, %s, %s, %s, 'queued')""",
        (jid, requested_by, tier, TIERS[tier]["model"], task, context, note))
    return jid


def get_job(jid):
    rows = sbos_common.pg_rows(
        """SELECT id, requested_by, tier, model, task, context, status,
                  result, error, prompt_tokens, completion_tokens,
                  created_at, started_at, finished_at
             FROM successbrian_os.subagent_jobs WHERE id = %s""", (jid,))
    if not rows:
        return None
    r = rows[0]
    keys = ["id", "requested_by", "tier", "model", "task", "context",
            "status", "result", "error", "prompt_tokens",
            "completion_tokens", "created_at", "started_at", "finished_at"]
    return dict(zip(keys, r))


def execute_job(jid):
    """Run one queued job on its tier and record the outcome. Never raises."""
    job = get_job(jid)
    if not job:
        return 3
    tier = job["tier"]
    sbos_common.pg_exec(
        """UPDATE successbrian_os.subagent_jobs
              SET status='running', started_at=now() WHERE id=%s""", (jid,))
    user = job["task"]
    if job.get("context"):
        user = "Context:\n" + job["context"] + "\n\nTask:\n" + user
    url = f"http://127.0.0.1:{TIERS[tier]['port']}/v1/chat/completions"
    try:
        text, usage = sbos_common.llm_chat(
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": user}],
            url=url, model=None,
            max_tokens=TIERS[tier]["max_tokens"],
            temperature=0.3, timeout=600)
        sbos_common.pg_exec(
            """UPDATE successbrian_os.subagent_jobs
                  SET status='done', result=%s, prompt_tokens=%s,
                      completion_tokens=%s, finished_at=now()
                WHERE id=%s""",
            (text, usage.get("prompt_tokens"), usage.get("completion_tokens"), jid))
        sbos_common.pulse(
            "subagent-" + tier,
            f"subagent {jid} done on {tier}: {job['task'][:80]}",
            {"job": jid, "tier": tier,
             "prompt_tokens": usage.get("prompt_tokens"),
             "completion_tokens": usage.get("completion_tokens")})
        return 0
    except Exception as e:  # noqa: BLE001 — a failed job is a record, not a crash
        sbos_common.pg_exec(
            """UPDATE successbrian_os.subagent_jobs
                  SET status='failed', error=%s, finished_at=now()
                WHERE id=%s""", (str(e)[:500], jid))
        sbos_common.pulse(
            "subagent-" + tier,
            f"subagent {jid} FAILED on {tier}: {str(e)[:120]}",
            {"job": jid, "tier": tier, "error": str(e)[:200]})
        return 2


def main():
    ap = argparse.ArgumentParser(description="Spawn a subagent on a chosen model tier")
    ap.add_argument("--task", help="the subagent's task (self-contained)")
    ap.add_argument("--tier", default="auto",
                    choices=["auto", "penny", "morpheus", "sonic"])
    ap.add_argument("--size", default=None, choices=["small", "medium", "large"],
                    help="auto-routing hint: small=penny, medium=morpheus, large=sonic")
    ap.add_argument("--context", default=None, help="context packet for the subagent")
    ap.add_argument("--requested-by", default="altair-chat")
    ap.add_argument("--run", action="store_true",
                    help="foreground: wait and print the result")
    ap.add_argument("--exact", action="store_true",
                    help="use exactly the named tier (no reroute on "
                         "overflow; the server queues the call)")
    ap.add_argument("--status", metavar="JOB_ID")
    ap.add_argument("--result", metavar="JOB_ID")
    ap.add_argument("--recent", nargs="?", const=10, type=int, metavar="N")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--worker", metavar="JOB_ID", help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.worker:
        return execute_job(args.worker)

    if args.probe:
        print(json.dumps(probe_all(), indent=2))
        print("SUBAGENT_OK")
        return 0

    ensure_table()

    if args.status or args.result:
        jid = args.status or args.result
        job = get_job(jid)
        if not job:
            print(f"error: no such job {jid}", file=sys.stderr)
            return 3
        if args.status:
            print(json.dumps({k: str(v) for k, v in job.items()
                              if k not in ("task", "context", "result")},
                             indent=2))
        else:
            print(f"status: {job['status']}  tier: {job['tier']}")
            if job["status"] == "done":
                print(job["result"] or "")
            elif job["status"] == "failed":
                print(f"error: {job['error']}")
        print("SUBAGENT_OK")
        return 0

    if args.recent is not None:
        rows = sbos_common.pg_rows(
            """SELECT id, tier, status, left(task, 70), created_at
                 FROM successbrian_os.subagent_jobs
                ORDER BY created_at DESC LIMIT %s""", (args.recent,))
        for r in rows:
            print(f"{r[0]}  {r[1]:9s} {r[2]:8s} {r[4]}  {r[3]}")
        print("SUBAGENT_OK")
        return 0

    if not args.task:
        print("error: --task is required", file=sys.stderr)
        return 1

    probes = probe_all()
    tier, note = choose_tier(args.tier, args.size, probes, exact=args.exact)
    if tier is None:
        print(json.dumps({"launched": None, "error": note, "probe": probes}))
        return 1
    jid = insert_job(tier, args.task, args.context, args.requested_by, note)

    if args.run:
        rc = execute_job(jid)
        job = get_job(jid)
        print(json.dumps({"launched": tier, "id": jid, "mode": "run",
                          "status": job["status"], "note": note}))
        if job["status"] == "done":
            print(job["result"] or "")
            print("SUBAGENT_OK")
            return 0
        print(f"error: {job['error']}", file=sys.stderr)
        return rc

    # Background: detached worker, same script, survives the caller.
    logf = open(f"/tmp/subagent-{jid}.log", "ab", buffering=0)
    subprocess.Popen(
        [sys.executable, os.path.abspath(__file__), "--worker", jid],
        stdout=logf, stderr=logf, stdin=subprocess.DEVNULL,
        start_new_session=True)
    print(f"subagent launched on {tier}: job {jid}" + (f" ({note})" if note else ""))
    print(json.dumps({"launched": tier, "id": jid, "mode": "background",
                      "note": note}))
    print("SUBAGENT_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
