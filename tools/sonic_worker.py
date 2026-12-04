#!/usr/bin/env python3
"""sonic_worker.py — the harness for the Sonic WORKER instance
(port 11440), built 2026-12-03 on Brian's order: "set up a
sonic model that has a harness or worker that lets it answer
faster."

Why this exists: the chat Sonic (11439) is a single slot with
a 256-token reasoning budget — work requests queued behind
chat for ~58s+ and short answers came back empty (the budget
ate them). The worker instance is a second llama-server on the
same weights: 2 parallel slots, reasoning budget 0, bounded
threads. Callers never block on it synchronously: they enqueue
a job here and collect the result.

  sonic_worker.py run            the worker loop (systemd)
  sonic_worker.py ask "prompt" [--tag T] [--wait 120]
  sonic_worker.py selftest

Jobs live in successbrian_os.sonic_jobs. The worker pulses
Lyra's table each cycle (worker_heartbeats convention via
clerk_checkins) and the queue is metered in loop_registry
('sonic-jobs-pending').
"""

import json
import sys
import time
import urllib.request

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import sbos_common  # noqa: E402

WORKER_URL = "http://127.0.0.1:11440/v1/chat/completions"
WORKER_MODEL = "qwen-a3b-worker"

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.sonic_jobs (
    id serial PRIMARY KEY,
    prompt text NOT NULL,
    max_tokens int NOT NULL DEFAULT 400,
    tag text,
    status text NOT NULL DEFAULT 'pending',
    result text,
    error text,
    created_at timestamptz NOT NULL DEFAULT now(),
    done_at timestamptz
)"""


def _ddl():
    sbos_common.pg_exec(DDL)


def ask(prompt, max_tokens=400, tag=None, wait=0):
    """Enqueue a job; optionally wait for its result.
    Returns (job_id, result_or_None)."""
    _ddl()
    jid = sbos_common.pg_one(
        "INSERT INTO successbrian_os.sonic_jobs (prompt, "
        "max_tokens, tag) VALUES (%s, %s, %s) RETURNING id",
        (prompt, max_tokens, tag))
    if not wait:
        return jid, None
    deadline = time.time() + wait
    while time.time() < deadline:
        row = sbos_common.pg_one(
            "SELECT status FROM successbrian_os.sonic_jobs "
            "WHERE id = %s", (jid,))
        if row == "done":
            return jid, sbos_common.pg_one(
                "SELECT result FROM successbrian_os.sonic_jobs "
                "WHERE id = %s", (jid,))
        if row == "failed":
            return jid, None
        time.sleep(2)
    return jid, None


def _complete(prompt, max_tokens):
    body = json.dumps({
        "model": WORKER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": max_tokens}).encode()
    req = urllib.request.Request(
        WORKER_URL, data=body,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.loads(r.read())
    msg = data["choices"][0]["message"]
    return msg.get("content") or ""


def run():
    _ddl()
    print("sonic worker harness: draining sonic_jobs -> 11440")
    idle_pulses = 0
    while True:
        conn = sbos_common.connect()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, prompt, max_tokens FROM "
            "successbrian_os.sonic_jobs WHERE status = 'pending' "
            "ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED")
        job = cur.fetchone()
        if job:
            cur.execute(
                "UPDATE successbrian_os.sonic_jobs SET status "
                "= 'running' WHERE id = %s", (job[0],))
        conn.commit()
        conn.close()
        if not job:
            idle_pulses += 1
            if idle_pulses % 30 == 0:
                sbos_common.pulse(
                    "sonic-worker", "harness alive, queue empty",
                    {"queue": "sonic_jobs"})
            time.sleep(2)
            continue
        jid, prompt, max_tokens = job
        try:
            result = _complete(prompt, max_tokens)
            sbos_common.pg_exec(
                "UPDATE successbrian_os.sonic_jobs SET status "
                "= 'done', result = %s, done_at = now() WHERE "
                "id = %s", (result, jid))
        except Exception as e:
            sbos_common.pg_exec(
                "UPDATE successbrian_os.sonic_jobs SET status "
                "= 'failed', error = %s, done_at = now() WHERE "
                "id = %s", (str(e)[:400], jid))
        sbos_common.pulse(
            "sonic-worker", f"job #{jid} processed",
            {"queue": "sonic_jobs", "job": jid})


def selftest():
    jid, result = ask("Reply with the single word: ok",
                      max_tokens=5, tag="selftest", wait=180)
    ok = result is not None and "ok" in result.lower()
    print(f"job #{jid}: {result!r}")
    print("SELFTEST " + ("OK" if ok else "FAILED"))
    return 0 if ok else 1


def main(argv):
    if len(argv) > 1 and argv[1] == "run":
        run()
        return 0
    if len(argv) > 1 and argv[1] == "selftest":
        return selftest()
    if len(argv) > 2 and argv[1] == "ask":
        wait = 0
        if "--wait" in argv:
            wait = int(argv[argv.index("--wait") + 1])
        tag = None
        if "--tag" in argv:
            tag = argv[argv.index("--tag") + 1]
        jid, result = ask(argv[2], tag=tag, wait=wait)
        print(f"job #{jid}")
        if result is not None:
            print(result)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
