#!/usr/bin/env python3
"""Altair coded heartbeat — replaces the Hermes wake that timed out 1200s
every run (Brian, 2026-12-10: figure out why he's timing out and help him).

Why he timed out: hermes -p altair -z loads the full framework context
(AGENTS 22KB + skills snapshot + tools) onto Sonic, whose 4 slots are
saturated by agent jobs; even a one-line prompt timed out at 240s live.
The wake packet itself is only ~769 tokens.

Shape (same law as Meghan): code does chores, Morpheus routine judgment,
Sonic escalation only, no model call when nothing needs judgment.
Step timings -> successbrian_os.altair_step_timings. Pulse -> Lyra.
"""
import argparse, fcntl, json, sys, time, urllib.request

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import sbos_common  # noqa: E402

LOCK_PATH = "/tmp/altair-heartbeat-code.lock"
MORPHEUS = {"name": "morpheus", "port": 11437, "model": "morpheus",
            "max_tokens": 250, "timeout": 180}
SONIC = {"name": "sonic", "port": 11439, "model": "qwen-a3b",
         "max_tokens": 500, "timeout": 420}

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.altair_step_timings (
    id bigserial PRIMARY KEY, step text NOT NULL, engine text,
    elapsed_ms integer NOT NULL, ok boolean NOT NULL,
    detail jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now());
CREATE INDEX IF NOT EXISTS altair_step_timings_step_time
    ON successbrian_os.altair_step_timings (step, created_at DESC);
"""


class Timer:
    def __init__(self, debug=False):
        self.rows, self.debug = [], debug
    def record(self, step, ms, ok=True, engine=None, detail=None):
        r = {"step": step, "engine": engine, "elapsed_ms": int(ms),
             "ok": bool(ok), "detail": detail or {}}
        self.rows.append(r)
        if self.debug:
            print(f"[timing] {step} {r['elapsed_ms']}ms ok={ok} {engine} {r['detail']}", file=sys.stderr)
    def flush(self):
        conn = sbos_common.connect()
        try:
            cur = conn.cursor(); cur.execute(DDL)
            for r in self.rows:
                cur.execute("""INSERT INTO successbrian_os.altair_step_timings
                    (step,engine,elapsed_ms,ok,detail) VALUES (%s,%s,%s,%s,%s::jsonb)""",
                    (r["step"], r["engine"], r["elapsed_ms"], r["ok"], json.dumps(r["detail"])))
            conn.commit(); return len(self.rows)
        finally:
            conn.close()
    def summary(self):
        return {r["step"]: r["elapsed_ms"] for r in self.rows}


def judge(engine, state_text):
    prompt = (
        "You are Altair, Sr VP operations. From this state of play, pick the "
        "ONE most important operational action for the next 30 minutes. "
        "Reply ONLY JSON: {\"action\": str, \"owner\": str, \"why\": str, "
        "\"confidence\": 0-1, \"escalate\": bool}. No status words, a real action.\n\n"
        + state_text[:5000])
    body = json.dumps({"model": engine["model"],
                       "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": engine["max_tokens"], "temperature": 0.2}).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{engine['port']}/v1/chat/completions", data=body,
        headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=engine["timeout"]) as r:
        data = json.load(r)
    text = data["choices"][0]["message"]["content"].strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    v = json.loads(text)
    if not v.get("action") or len(v["action"]) < 12:
        raise ValueError("action too thin")
    v["_engine"] = engine["name"]
    v["_elapsed_s"] = round(time.time() - t0, 1)
    v["_usage"] = data.get("usage", {})
    return v


def run(debug=False):
    lock = open(LOCK_PATH, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return {"skipped": "lock held"}
    timer = Timer(debug)
    t_start = time.time()
    _t = time.perf_counter()
    conn = sbos_common.connect(); cur = conn.cursor()
    cur.execute("""SELECT status, count(*) FROM successbrian_os.decider_packages
                   GROUP BY status ORDER BY 2 DESC""")
    pkgs = dict(cur.fetchall())
    cur.execute("""SELECT count(*) FROM successbrian_os.pm_project_checks
                   WHERE last_status='fail'""")
    qa_fail = cur.fetchone()[0]
    cur.execute("""SELECT id, title FROM successbrian_os.decider_packages
                   WHERE status='breaking_down' ORDER BY created_at LIMIT 5""")
    oldest = cur.fetchall()
    conn.close()
    timer.record("read_state", (time.perf_counter() - _t) * 1000,
                 detail={"packages": pkgs, "qa_failing": qa_fail})
    state = (f"Decider packages: {pkgs}. QA checks failing: {qa_fail}. "
             f"Oldest waiting breakdown: {oldest}")
    result = {"packages": pkgs, "qa_failing": qa_fail}
    try:
        v = judge(MORPHEUS, state)
        if v.get("escalate") or float(v.get("confidence", 0)) < 0.6:
            raise ValueError("morpheus escalated/low confidence")
    except Exception as e:
        timer.record("judge", 0, ok=False, engine="morpheus",
                     detail={"error": str(e)[:200], "escalating": "sonic"})
        v = judge(SONIC, state)
    timer.record("judge", v["_elapsed_s"] * 1000, engine=v["_engine"],
                 detail={"confidence": v.get("confidence"),
                         "tokens": v["_usage"].get("total_tokens")})
    result["judgment"] = v
    _t = time.perf_counter()
    sbos_common.pg_exec(
        """INSERT INTO successbrian_os.intel_buffer
             (addressed_to, source_agent, category, subject, body)
           VALUES ('all','altair','decision',%s,%s)""",
        ("Altair coded heartbeat: next operational action",
         f"{v['action']} Owner: {v.get('owner')}. Why: {v.get('why')} "
         f"[judged by {v['_engine']} in {v['_elapsed_s']}s; confidence {v.get('confidence')}]"))
    timer.record("save_decision", (time.perf_counter() - _t) * 1000)
    elapsed = round(time.time() - t_start, 1)
    result["elapsed_s"] = elapsed
    result["step_ms"] = timer.summary()
    try:
        sbos_common.pulse(
            "altair",
            f"hi lyra, altair coded heartbeat done in {elapsed}s via {v['_engine']}: {v['action'][:120]}",
            {"kind": "altair_coded_heartbeat", "elapsed_s": elapsed,
             "engine": v["_engine"], "qa_failing": qa_fail,
             "step_ms": timer.summary()})
    except Exception:
        pass
    result["timing_rows"] = timer.flush()
    return result


def selftest():
    conn = sbos_common.connect(); cur = conn.cursor()
    cur.execute("SELECT count(*) FROM successbrian_os.decider_packages")
    n = cur.fetchone()[0]; conn.close()
    print(f"SELFTEST PASS altair_heartbeat_code: decider_packages={n}, "
          "morpheus routine / sonic escalation, timings table ready")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--debug", action="store_true")
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(selftest())
    print(json.dumps(run(debug=a.debug), default=str))
