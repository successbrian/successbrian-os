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

On-demand management (added 2026-12-06, Brian's order "you
act" on the Sonic memory lever, pm_steps 17213): the worker
instance holds a second full copy of the weights in iGPU GTT
(~29 GB). Measured 2026-12-05/06: GTT 68.5/68.7 GB used, RAM
~1.5 GB available, swap ~76 GB used, a 32-token chat request
took 146.6 s wall (~138 s of it queue wait). The queue this
harness drains had ZERO arrivals in the 24 h before the
change (45 jobs ever, all from a 2026-12-04 pilot burst), so
the harness now manages the instance: it starts
sonic-worker.service when a job arrives and the worker is
down (model load ~90 s), and stops it after IDLE_STOP_SECONDS
with an empty queue. A job that arrives while the worker is
down is NEVER failed for that reason: connection errors
requeue the job (attempts capped) instead of failing it.
Reversible: remove the idle-stop block and the worker stays
resident as before.
"""

import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import sbos_common  # noqa: E402

WORKER_URL = "http://127.0.0.1:11440/v1/chat/completions"
WORKER_HEALTH = "http://127.0.0.1:11440/health"
WORKER_MODEL = "qwen-a3b-worker"
WORKER_UNIT = "sonic-worker.service"
IDLE_STOP_SECONDS = 900      # stop the worker after 15 min jobless
START_WAIT_SECONDS = 300     # model load measured ~86 s (2026-12-04)
MAX_CONN_ATTEMPTS = 5        # requeues before a conn failure is final

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.sonic_jobs (
    id serial PRIMARY KEY,
    prompt text NOT NULL,
    max_tokens int NOT NULL DEFAULT 400,
    tag text,
    status text NOT NULL DEFAULT 'pending',
    result text,
    error text,
    attempts int NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    done_at timestamptz
)"""


def _ddl():
    sbos_common.pg_exec(DDL)
    sbos_common.pg_exec(
        "ALTER TABLE successbrian_os.sonic_jobs "
        "ADD COLUMN IF NOT EXISTS attempts int NOT NULL DEFAULT 0")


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


def _worker_healthy():
    try:
        req = urllib.request.Request(WORKER_HEALTH)
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status == 200
    except Exception:
        return False


def _systemctl(verb):
    return subprocess.run(
        ["sudo", "-n", "systemctl", verb, WORKER_UNIT],
        capture_output=True, text=True, timeout=120)


def _ensure_worker():
    """Start the worker instance if it is down; wait for health.
    Returns True when the worker is ready to take a job."""
    if _worker_healthy():
        return True
    print("sonic worker harness: worker down - starting "
          + WORKER_UNIT, flush=True)
    try:
        _systemctl("start")
    except Exception as e:
        print(f"sonic worker harness: systemctl start failed: {e}",
              flush=True)
    deadline = time.time() + START_WAIT_SECONDS
    while time.time() < deadline:
        if _worker_healthy():
            print("sonic worker harness: worker healthy", flush=True)
            return True
        time.sleep(5)
    return _worker_healthy()


def _stop_worker_idle():
    try:
        _systemctl("stop")
        print("sonic worker harness: worker stopped (idle window "
              "reached; its GTT copy is freed - the next job "
              "restarts it)", flush=True)
        sbos_common.pulse(
            "sonic-worker", "worker stopped (idle)",
            {"queue": "sonic_jobs"})
    except Exception as e:
        print(f"sonic worker harness: idle stop failed: {e}",
              flush=True)


def run():
    _ddl()
    print("sonic worker harness: draining sonic_jobs -> 11440 "
          "(on-demand: starts the worker for jobs, stops it "
          f"after {IDLE_STOP_SECONDS}s idle)", flush=True)
    idle_pulses = 0
    last = sbos_common.pg_one(
        "SELECT coalesce(max(done_at), max(created_at)) FROM "
        "successbrian_os.sonic_jobs")
    last_activity = time.time()
    if last is not None:
        try:
            last_activity = last.timestamp()
        except Exception:
            pass
    worker_up = _worker_healthy()
    while True:
        conn = sbos_common.connect()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, prompt, max_tokens, attempts FROM "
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
            if worker_up and (time.time() - last_activity
                              > IDLE_STOP_SECONDS):
                _stop_worker_idle()
                worker_up = False
            time.sleep(2)
            continue
        jid, prompt, max_tokens, attempts = job
        if not _ensure_worker():
            sbos_common.pg_exec(
                "UPDATE successbrian_os.sonic_jobs SET status "
                "= 'pending', attempts = attempts + 1, error = "
                "'worker unavailable; requeued' WHERE id = %s",
                (jid,))
            worker_up = False
            time.sleep(30)
            continue
        worker_up = True
        try:
            result = _complete(prompt, max_tokens)
            sbos_common.pg_exec(
                "UPDATE successbrian_os.sonic_jobs SET status "
                "= 'done', result = %s, done_at = now() WHERE "
                "id = %s", (result, jid))
            last_activity = time.time()
        except (urllib.error.URLError, ConnectionError,
                OSError) as e:
            worker_up = False
            if attempts + 1 >= MAX_CONN_ATTEMPTS:
                sbos_common.pg_exec(
                    "UPDATE successbrian_os.sonic_jobs SET status "
                    "= 'failed', attempts = attempts + 1, error "
                    "= %s, done_at = now() WHERE id = %s",
                    (str(e)[:400], jid))
            else:
                sbos_common.pg_exec(
                    "UPDATE successbrian_os.sonic_jobs SET status "
                    "= 'pending', attempts = attempts + 1, error "
                    "= %s WHERE id = %s",
                    (("conn error; requeued: "
                      + str(e))[:400], jid))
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
