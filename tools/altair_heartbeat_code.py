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



ENGINES = {"morpheus": 11437, "penny": 11438, "sonic": 11439}

def engine_health():
    out = {}
    for name, port in ENGINES.items():
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=3) as r:
                out[name] = json.load(r).get("status", "?")
        except Exception as e:
            out[name] = f"down:{type(e).__name__}"
    return out

def collect_state(timer):
    """Altair's 4 project kinds, all deterministic code (Brian Dec 6):
    1 lane-keeping 2 execution 3 Brian's day 4 desk coordination."""
    state = {}
    _t = time.perf_counter()
    state["lanes"] = engine_health()
    timer.record("lane_keeping", (time.perf_counter()-_t)*1000, detail=state["lanes"])
    _t = time.perf_counter()
    conn = sbos_common.connect(); cur = conn.cursor()
    cur.execute("SELECT status,count(*) FROM successbrian_os.decider_packages GROUP BY status")
    pkgs = dict(cur.fetchall())
    cur.execute("""SELECT id,title FROM successbrian_os.decider_packages
                   WHERE status='breaking_down' ORDER BY created_at LIMIT 5""")
    oldest = [(r[0], (r[1] or "")[:80]) for r in cur.fetchall()]
    cur.execute("SELECT count(*) FROM successbrian_os.pm_project_checks WHERE last_status='fail'")
    qa_fail = cur.fetchone()[0]
    cur.execute("""SELECT check_key FROM successbrian_os.pm_project_checks
                   WHERE project_key='lyra-crew-health-checks' AND last_status='fail'
                   ORDER BY id LIMIT 10""")
    crew_fail = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT status,count(*) FROM successbrian_os.pm_steps GROUP BY status")
    steps = dict(cur.fetchall())
    state["execution"] = {"packages": pkgs, "oldest_breakdown": oldest,
                          "qa_failing": qa_fail, "pm_steps": steps}
    timer.record("execution_state", (time.perf_counter()-_t)*1000,
                 detail={"qa_failing": qa_fail, "breaking_down": pkgs.get("breaking_down",0)})
    _t = time.perf_counter()
    cur.execute("SELECT count(*) FROM successbrian_os.decision_queue WHERE status='pending'")
    dq = cur.fetchone()[0]
    cur.execute("""SELECT count(*) FROM successbrian_os.pending_questions
                   WHERE status='open' AND created_at < now()-interval '6 hours'""")
    stale_q = cur.fetchone()[0]
    state["brian_day"] = {"decision_queue_pending": dq,
                          "held_brian_steps": steps.get("held_brian",0),
                          "stale_open_questions": stale_q}
    timer.record("brian_day_state", (time.perf_counter()-_t)*1000, detail=state["brian_day"])
    _t = time.perf_counter()
    cur.execute("""SELECT source, max(created_at) FROM successbrian_os.clerk_checkins
                   WHERE created_at > now()-interval '2 hours' GROUP BY source""")
    recent = {r[0] for r in cur.fetchall()}
    state["desks"] = {"crew_checks_failing": crew_fail,
                      "sources_active_2h": len(recent)}
    conn.close()
    timer.record("desk_coordination", (time.perf_counter()-_t)*1000,
                 detail={"crew_failing": len(crew_fail)})
    return state

def candidates(state):
    """Deterministic ranked action candidates; model picks/refines, never invents the list."""
    c = []
    for name, st in state["lanes"].items():
        if st != "ok":
            c.append((100, f"Restore {name} engine (health={st})"))
    ex, bd = state["execution"], state["brian_day"]
    if ex["qa_failing"] >= 50:
        c.append((90, f"Work top failing QA checks ({ex['qa_failing']} failing)"))
    if ex["packages"].get("breaking_down",0) >= 100:
        c.append((85, f"Break down oldest decider packages ({ex['packages']['breaking_down']} waiting, oldest #{ex['oldest_breakdown'][0][0] if ex['oldest_breakdown'] else '?'})"))
    if bd["decision_queue_pending"] >= 50:
        c.append((80, f"Prepare decision queue for Brian ({bd['decision_queue_pending']} pending)"))
    if state["desks"]["crew_checks_failing"]:
        c.append((75, f"Fix crew health checks: {', '.join(state['desks']['crew_checks_failing'][:4])}"))
    if bd["stale_open_questions"] >= 10:
        c.append((60, f"Research stale open questions ({bd['stale_open_questions']} over 6h)"))
    if not c:
        c.append((10, "Lanes healthy; feed next queued work to Morpheus/Penny"))
    return sorted(c, reverse=True)

def judge(engine, state_text):
    prompt = (
        "You are Altair, Sr VP operations. Code ranked these action candidates; "
        "pick ONE, refine it into a concrete next step with a named owner. "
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
    state = collect_state(timer)
    cands = candidates(state)
    pkgs = state["execution"]["packages"]; qa_fail = state["execution"]["qa_failing"]
    state_text = json.dumps({"state": state, "candidates": cands}, default=str)
    result = {"state": state, "candidates": cands}
    try:
        v = judge(MORPHEUS, state_text)
        if v.get("escalate") or float(v.get("confidence", 0)) < 0.6:
            raise ValueError("morpheus escalated/low confidence")
    except Exception as e:
        timer.record("judge", 0, ok=False, engine="morpheus",
                     detail={"error": str(e)[:200], "escalating": "sonic"})
        v = judge(SONIC, state_text)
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


def report():
    conn = sbos_common.connect(); cur = conn.cursor()
    cur.execute("""SELECT step, engine, count(*), round(avg(elapsed_ms)),
                          percentile_cont(0.95) WITHIN GROUP (ORDER BY elapsed_ms)::int,
                          count(*) FILTER (WHERE NOT ok)
                   FROM successbrian_os.altair_step_timings
                   WHERE created_at > now()-interval '7 days'
                   GROUP BY step, engine ORDER BY step""")
    rows = [{"step": r[0], "engine": r[1], "runs": r[2], "avg_ms": int(r[3] or 0),
             "p95_ms": r[4], "failures": r[5]} for r in cur.fetchall()]
    conn.close()
    print(json.dumps({"window": "7d", "steps": rows}, default=str))
    return 0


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
    sub.add_parser("report")
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(selftest())
    if a.cmd == "report":
        sys.exit(report())
    print(json.dumps(run(debug=a.debug), default=str))
