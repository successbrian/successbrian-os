#!/usr/bin/env python3
"""priority_pass.py — the ecosystem priority pass (PROPOSAL ONLY).

Brian's ruling (2026-11-08): build the priority pass, proposal-
only ranker first. Three roles, each in its established seat:

  CLERK (sensor) — deterministic word-rule priority SIGNALS
  stamped onto work the clerk has already sorted: deadline,
  money, person-waiting, goal-named. Reasons in words, no scores
  hidden inside the stamp (the stamp IS the reason).

  SONIC (ranker) — a volume pass over the open work across
  systems (tasks, PM steps, engine queues, blog pipeline runs,
  signalled captures): a deterministic pre-rank picks candidates
  from the recorded fields, then Sonic produces ONE ranked
  next-in-line list with a reason and the goal served per item.

  REAP (arbiter) — when top items compete for one scarce
  resource (Brian's time in a tight window, an engine with a
  backed-up queue, budget attention), the conflict is enqueued
  to reap_queue as 'priority-arbitration'. REAP's verdicts are
  read back into the next pass's proposal.

PROPOSAL ONLY: this module writes exactly three things — signal
rows (its own table), REAP arbitration jobs, and ONE proposal
capture per run. It NEVER mutates a task label, a queue priority,
a step, or the calendar. Write-back is Brian's ruling to give.

CLI:
  priority_pass.py stamp     stamp signals on sorted captures
  priority_pass.py rank      one ranked proposal (files capture)
  priority_pass.py run       stamp + rank
  priority_pass.py selftest
"""

import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402

SIGNALS_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.priority_signals (
    id serial PRIMARY KEY,
    source_type text NOT NULL,
    source_id integer NOT NULL,
    signal text NOT NULL,
    reason text,
    stamped_by text NOT NULL DEFAULT 'clerk',
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (source_type, source_id, signal)
);
"""

SIGNAL_RULES = {
    "deadline": ["deadline", "due by", "expires", "expiring",
                 "last day", "final notice", "overdue", "past due"],
    "money": ["$", "price", "cost", "budget", "invoice", "payment",
              "refund", "subscription", "renewal"],
    "person_waiting": ["waiting", "asked", "reply", "respond",
                       "follow up", "follow-up", "unanswered",
                       "needs brian", "needs your"],
    "goal_named": ["gotbackup", "trafficstreemz", "contactflowcrm",
                   "oliabo", "chicago tardis", "sonic", "reap",
                   "shakespeare", "morpheus", "penny"],
}


def signals_for(text):
    """Word rules: [(signal, matched words)] — reasons in words."""
    low = " " + (text or "").lower() + " "
    out = []
    for signal, words in SIGNAL_RULES.items():
        hits = [w for w in words if w in low]
        if hits:
            out.append((signal, hits))
    return out


def ensure():
    sbos_common.pg_exec(SIGNALS_DDL)


def stamp(limit=200):
    """Clerk's stamp: signals for sorted captures not yet stamped."""
    ensure()
    rows = sbos_common.pg_rows(
        "SELECT c.id, c.title, left(c.raw_text, 1500) "
        "FROM atlas.scattered_captures c "
        "WHERE c.status <> 'raw' AND NOT EXISTS ("
        "  SELECT 1 FROM successbrian_os.priority_signals s "
        "  WHERE s.source_type = 'capture' AND s.source_id = c.id) "
        "ORDER BY c.id DESC LIMIT %s", (limit,))
    n = 0
    for cid, title, raw in rows:
        for signal, hits in signals_for((title or "") + " " + (raw or "")):
            sbos_common.pg_exec(
                "INSERT INTO successbrian_os.priority_signals "
                "(source_type, source_id, signal, reason, stamped_by) "
                "VALUES ('capture', %s, %s, %s, 'clerk') "
                "ON CONFLICT DO NOTHING",
                (cid, signal,
                 "matched words: " + ", ".join(hits[:4])))
            n += 1
    return len(rows), n


# ------------------------------------------------------------ gather

def candidates(today):
    """Deterministic pre-rank from recorded fields. Each candidate:
    {source, id, title, score, why, signals}."""
    out = []

    def add(source, sid, title, score, why, signals=None, **kw):
        d = {"source": source, "id": sid,
             "title": (title or "")[:110], "score": score,
             "why": why, "signals": signals or []}
        d.update(kw)
        out.append(d)

    label_pts = {"critical": 40, "high": 30, "medium": 20, "low": 10}
    for tid, title, prio, tdate, goal_id, assigned in sbos_common.pg_rows(
            "SELECT id, title, priority, target_date, goal_id, "
            "assigned_to FROM successbrian_os.tasks "
            "WHERE status NOT IN ('completed','cancelled','archived') "
            "AND assigned_to IN ('brian','altair','dealsdesk',"
            "'successbrian-os') LIMIT 200"):
        s = label_pts.get((prio or "").lower(), 12)
        why = [f"label {prio or 'unset'}"]
        if tdate:
            d = (tdate - today).days
            if d < 0:
                s += 25
                why.append(f"target {-d}d overdue")
            elif d <= 3:
                s += 20
                why.append(f"target in {d}d")
            elif d <= 7:
                s += 12
                why.append(f"target in {d}d")
            elif d <= 14:
                s += 6
                why.append(f"target in {d}d")
        if goal_id:
            s += 5
            why.append("goal-linked")
        add("task", tid, title, s, "; ".join(why), assigned=assigned)

    for sid, title, prio, created in sbos_common.pg_rows(
            "SELECT id, title, priority, created_at "
            "FROM successbrian_os.pm_steps WHERE status = 'queued' "
            "AND title NOT ILIKE '%selftest%' "
            "ORDER BY created_at DESC LIMIT 120"):
        s = 15 + max(-8, min(10, int((prio or 50) - 50) // 5))
        add("pm_step", sid, title, s,
            f"pm priority {prio}; queued since {created:%Y-%m-%d}")

    for engine in ("sonic", "morpheus", "penny", "reap"):
        table = f"successbrian_os.{engine}_queue"
        for jid, title, prio, created in sbos_common.pg_rows(
                f"SELECT id, title, priority, created_at FROM {table} "
                "WHERE status = 'queued' ORDER BY priority, created_at "
                "LIMIT 10"):
            s = 14 + max(0, (100 - int(prio or 100)) // 10)
            add(f"{engine}_queue", jid, title, s,
                f"queued at priority {prio}", cur_priority=prio)

    for rid, topic, stage in sbos_common.pg_rows(
            "SELECT id, topic, stage FROM "
            "campaignsdesk.blog_pipeline_runs "
            "WHERE stage <> 'qa_passed' LIMIT 10"):
        add("blog_run", rid, f"[{stage}] {topic}", 16,
            "blog pipeline run awaiting its next stage")

    sig_rows = sbos_common.pg_rows(
        "SELECT s.source_id, string_agg(s.signal, ', '), "
        "c.title FROM successbrian_os.priority_signals s "
        "JOIN atlas.scattered_captures c ON c.id = s.source_id "
        "WHERE s.source_type = 'capture' "
        "AND c.created_at > now() - interval '14 days' "
        "GROUP BY s.source_id, c.title ORDER BY count(*) DESC "
        "LIMIT 40")
    for cid, sigs, title in sig_rows:
        sig_list = [x.strip() for x in sigs.split(",")]
        add("capture", cid, title, 10 + 6 * len(sig_list),
            "clerk signals", sig_list)

    out.sort(key=lambda c: -c["score"])
    capped, per = [], {}
    for c in out:
        per[c["source"]] = per.get(c["source"], 0) + 1
        if per[c["source"]] <= 12:
            capped.append(c)
        if len(capped) >= 30:
            break
    return capped


def detect_conflicts(cands, today):
    """Deterministic scarce-resource conflicts among top items."""
    conflicts = []
    brian_hot = [c for c in cands if c["source"] == "task"
                 and c["score"] >= 55]
    if len(brian_hot) >= 3:
        conflicts.append({
            "resource": "brian-time",
            "items": brian_hot[:5],
            "question": "These high-scoring Brian tasks cluster "
                        "together; which order serves the goals "
                        "best, and what should slip?"})
    money = [c for c in cands[:12] if "money" in c["signals"]]
    if len(money) >= 2:
        conflicts.append({
            "resource": "budget-attention",
            "items": money[:4],
            "question": "Multiple money-signalled items rank high; "
                        "which deserves budget attention first?"})
    for engine in ("sonic", "morpheus", "penny", "reap"):
        n = sbos_common.pg_one(
            f"SELECT count(*) FROM successbrian_os.{engine}_queue "
            "WHERE status = 'queued'")
        if n and int(n) >= 5:
            conflicts.append({
                "resource": f"engine:{engine}",
                "items": [c for c in cands
                          if c["source"] == f"{engine}_queue"][:5],
                "question": f"{engine} has {n} queued jobs; which "
                            "should run first?"})
    return conflicts


def enqueue_conflicts(conflicts):
    """REAP arbitration jobs, deduped by resource within 7 days."""
    made = []
    for cf in conflicts:
        recent = sbos_common.pg_one(
            "SELECT count(*) FROM successbrian_os.reap_queue "
            "WHERE kind = 'priority-arbitration' AND title LIKE %s "
            "AND created_at > now() - interval '7 days'",
            ("%" + cf["resource"] + "%",))
        if recent and int(recent) > 0:
            continue
        job = sbos_common.engine_job_enqueue(
            "reap", "priority_pass", "priority-arbitration",
            "Priority arbitration: " + cf["resource"],
            payload={"resource": cf["resource"],
                     "question": cf["question"],
                     "items": [{"source": i["source"], "id": i["id"],
                                "title": i["title"], "why": i["why"]}
                               for i in cf["items"]]},
            source_ref="priority_pass")
        made.append((cf["resource"], job))
    return made


def reap_results():
    rows = sbos_common.pg_rows(
        "SELECT id, title, left(result, 900) FROM "
        "successbrian_os.reap_queue WHERE "
        "kind = 'priority-arbitration' AND status = 'done' "
        "ORDER BY id DESC LIMIT 3")
    return rows


# ------------------------------------------------------------ rank

def rank(cands, today):
    """Sonic's ranking pass. Falls back to the deterministic order
    (labeled as such) if Sonic cannot answer — never faked."""
    lines = []
    for i, c in enumerate(cands, 1):
        lines.append(
            f"{i}. [{c['source']}#{c['id']}] {c['title']} "
            f"(pre-rank score {c['score']}: {c['why']}"
            + (f"; signals: {', '.join(c['signals'])}"
               if c["signals"] else "") + ")")
    prompt = (
        "You are Sonic, running the ecosystem priority pass. Below "
        "are the open work items across Brian's systems, pre-ranked "
        "by recorded fields. Produce the ranked NEXT-IN-LINE list: "
        "the top 12, in the order the ecosystem should work them. "
        "For each, one line:\n"
        "RANK <n> | <source>#<id> | <one-line reason> | goal: "
        "<the goal it serves, or 'operations'>\n"
        "Rules: Brian's own dated/critical items outrank machine "
        "housekeeping; money and deadline signals raise an item; a "
        "person waiting raises an item; never rank a selftest or "
        "test item. After the list, add one line: 'WATCH: ' naming "
        "the biggest risk you see in the pile.\n\n"
        + "\n".join(lines))
    try:
        text, _u = sbos_common.llm_chat(
            prompt=sbos_common.budget_prompt(
                prompt, sbos_common.SONIC_KV_AUTO_DEEP),
            url=sbos_common.SONIC_URL,
            model=sbos_common.SONIC_MODEL, max_tokens=1100,
            temperature=0.2, timeout=1200)
        if "RANK 1" in text.upper():
            return text.strip(), "sonic"
    except Exception as e:
        print("sonic ranking failed:", e)
    fallback = "\n".join(
        f"RANK {i} | {c['source']}#{c['id']} | pre-rank: {c['why']} "
        f"| goal: operations"
        for i, c in enumerate(cands[:12], 1))
    return fallback, "deterministic fallback (Sonic unavailable)"


def file_proposal(today, ranked, ranked_by, conflicts, made, results,
                  n_stamp_rows, n_stamp_signals):
    import base64 as b64
    import subprocess

    def b64sql(s):
        return ("convert_from(decode('%s','base64'),'UTF8')"
                % b64.b64encode(s.encode()).decode())

    title = (f"PRIORITY PASS {today.isoformat()} — ranked "
             "next-in-line (PROPOSAL)")
    parts = [
        "PROPOSAL ONLY — this pass reordered nothing. Write-back "
        "is Brian's ruling.",
        f"Ranked by: {ranked_by}. Clerk stamps this pass: "
        f"{n_stamp_signals} signals on {n_stamp_rows} captures.",
        "", "NEXT IN LINE:", ranked, ""]
    if conflicts:
        parts.append("CONFLICTS SENT TO REAP:")
        for cf in conflicts:
            parts.append(f"- {cf['resource']}: {cf['question']}")
        parts.append("")
    if made:
        parts.append("REAP arbitration jobs enqueued: "
                     + ", ".join(f"{r} -> reap job #{j}"
                                 for r, j in made))
    if results:
        parts.append("")
        parts.append("REAP ARBITRATION RESULTS ON RECORD:")
        for jid, jtitle, jres in results:
            parts.append(f"- job #{jid} {jtitle}: {jres}")
    raw = "\n".join(parts)
    context = ("Filed by the priority pass (Brian's ruling "
               "2026-11-08, proposal-only ranker first): clerk "
               "signals, Sonic ranking, REAP conflict arbitration. "
               "Nothing was reordered by this filing.")
    sql = ("insert into atlas.scattered_captures "
           "(title, raw_text, context, status) values "
           f"({b64sql(title)}, {b64sql(raw)}, {b64sql(context)}, "
           "'raw') returning id")
    p = subprocess.run(["psql", "-d", "ecosystem_central", "-t",
                        "-A", "-c", sql], capture_output=True,
                       text=True, timeout=60)
    return (p.stdout or "").strip(), raw


def run(do_stamp=True, do_rank=True):
    today = dt.date.today()
    n_rows = n_sigs = 0
    if do_stamp:
        n_rows, n_sigs = stamp()
        print(f"stamps: {n_sigs} signals on {n_rows} captures")
    if not do_rank:
        return
    cands = candidates(today)
    print(f"candidates: {len(cands)}")
    conflicts = detect_conflicts(cands, today)
    made = enqueue_conflicts(conflicts)
    ranked, by = rank(cands, today)
    results = reap_results()
    cid, raw = file_proposal(today, ranked, by, conflicts, made,
                             results, n_rows, n_sigs)
    print(f"proposal filed as capture #{cid} (ranked by {by})")
    print(raw)


# ------------------------------------------------------------ resort
# Brian's ruling (2026-11-08 09:17 CST): a REAL priority system.
# Every hour: (H) the hourly obligations are the first block;
# (W) all open work is re-scored and RE-SORTED from current state
# — uncompleted items never keep a stale rank, they re-enter and
# re-rank; (B) the engine queues get their priority numbers
# written back from the new order (machine scheduling — the
# system's own queues), logged in the order table with the
# original priority kept. Brian's task labels and the calendar
# are NEVER mutated by the resort.

ORDER_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.priority_order (
    id serial PRIMARY KEY,
    hour timestamptz NOT NULL,
    rank integer NOT NULL,
    block text NOT NULL DEFAULT 'work',
    source_type text NOT NULL,
    source_id integer,
    title text,
    score integer,
    sonic_note text,
    orig_priority integer,
    new_priority integer,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS priority_order_hour_idx
    ON successbrian_os.priority_order (hour, rank);
"""

HOURLY_JOBS = [
    ("clerk sweep (scatter sorting)", "scatter-clerk.log"),
    ("clerk package builder", "package-builder.log"),
    ("clerk reconcile + integrity", "clerk-reconcile.log"),
    ("blogscan (blog pipeline intel)", "blogscan.log"),
    ("priority resort (this job)", "prio.log"),
]

MOVE_RE = None  # compiled in sonic_adjust


def sonic_adjust(cands, today):
    """Sonic may move up to 5 of the top 25, with reasons. The
    deterministic order is the floor: if Sonic is unavailable or
    returns nothing parseable, it stands, labeled as such."""
    import re as _re
    top = cands[:25]
    lines = [f"{i}. [{c['source']}#{c['id']}] {c['title']} "
             f"(score {c['score']}: {c['why']})"
             for i, c in enumerate(top, 1)]
    prompt = (
        "You are Sonic, adjusting the ecosystem's hourly priority "
        "order. The list below is pre-ranked from recorded fields. "
        "You may move AT MOST 5 items. Reply with lines only:\n"
        "MOVE <list number> TO <new rank> | <one-line reason>\n"
        "or the single line: NO MOVES\n"
        "Judge by: a person waiting beats machine housekeeping; "
        "deadlines and money beat routine; goal-serving work beats "
        "ungrounded work. Do not invent facts about items.\n\n"
        + "\n".join(lines))
    try:
        text, _u = sbos_common.llm_chat(
            prompt=sbos_common.budget_prompt(
                prompt, sbos_common.SONIC_KV_AUTO),
            url=sbos_common.SONIC_URL,
            model=sbos_common.SONIC_MODEL, max_tokens=500,
            temperature=0.2, timeout=1200)
    except Exception as e:
        return cands, [], f"deterministic (Sonic unavailable: {e})"
    moves = []
    for ln in (text or "").splitlines():
        m = _re.match(r"\s*MOVE\s+(\d+)\s+TO\s+(\d+)\s*\|\s*(.+)",
                      ln, _re.I)
        if m:
            moves.append((int(m.group(1)), int(m.group(2)),
                          m.group(3).strip()))
    if not moves:
        return cands, [], "deterministic (Sonic made no moves)"
    order = list(cands)
    notes = []
    for src_n, dst, reason in moves[:5]:
        if not (1 <= src_n <= len(top)):
            continue
        item = top[src_n - 1]
        order.remove(item)
        dst = max(1, min(len(order) + 1, dst))
        order.insert(dst - 1, item)
        item["sonic_note"] = reason
        notes.append(f"{item['source']}#{item['id']} -> rank {dst}: "
                     f"{reason}")
    return order, notes, "sonic-adjusted"


def resort():
    import base64 as b64
    import os as _os
    import subprocess

    ensure()
    sbos_common.pg_exec(ORDER_DDL)
    now = dt.datetime.now()
    hour = now.replace(minute=0, second=0, microsecond=0)
    n_rows, n_sigs = stamp()
    today = dt.date.today()
    cands = candidates(today)
    conflicts = detect_conflicts(cands, today)
    made = enqueue_conflicts(conflicts)
    ordered, notes, by = sonic_adjust(cands, today)

    prev = sbos_common.pg_rows(
        "SELECT source_type, source_id FROM "
        "successbrian_os.priority_order WHERE block = 'work' "
        "ORDER BY hour DESC, rank ASC LIMIT 1")
    prev_top = (prev[0][0], prev[0][1]) if prev else None

    # waiting-on-Brian block (not workable — surfaced, never ranked
    # as work)
    waiting = sbos_common.pg_rows(
        "SELECT id, title FROM successbrian_os.pm_steps "
        "WHERE status = 'held_brian' LIMIT 10")

    logdir = "/home/successbrian/logs"
    rank = 0
    rows = []
    for name, logf in HOURLY_JOBS:
        rank += 1
        ran = ""
        try:
            mt = dt.datetime.fromtimestamp(
                _os.path.getmtime(_os.path.join(logdir, logf)))
            ran = "ran this hour" if mt >= hour else "last ran " \
                + mt.strftime("%H:%M")
        except Exception:
            ran = "no log found"
        rows.append((rank, "hourly", "hourly_job", None,
                     f"{name} — {ran}", None, None, None, None))
    engine_rank = 0
    writebacks = []
    for c in ordered:
        rank += 1
        new_p = None
        src = c["source"]
        if src.endswith("_queue"):
            engine_rank += 1
            new_p = engine_rank * 10
            cur = c.get("cur_priority")
            if cur is not None and int(cur) != new_p:
                sbos_common.pg_exec(
                    f"UPDATE successbrian_os.{src} "
                    "SET priority = %s WHERE id = %s "
                    "AND status = 'queued'", (new_p, c["id"]))
                writebacks.append(
                    f"{src}#{c['id']} priority {cur} -> {new_p}")
        rows.append((rank, "work", src, c["id"], c["title"],
                     c["score"], c.get("sonic_note"),
                     c.get("cur_priority"), new_p))
    for wid, wtitle in waiting:
        rank += 1
        rows.append((rank, "waiting", "pm_step", wid,
                     wtitle, None, None, None, None))
    for r in rows:
        sbos_common.pg_exec(
            "INSERT INTO successbrian_os.priority_order "
            "(hour, rank, block, source_type, source_id, title, "
            "score, sonic_note, orig_priority, new_priority) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (hour,) + r)

    new_top = None
    for r in rows:
        if r[1] == "work":
            new_top = (r[2], r[3])
            break
    top_changed = prev_top is not None and prev_top != new_top
    print(f"resort for hour {hour.isoformat()}: {len(rows)} rows "
          f"({len(HOURLY_JOBS)} hourly, {len(ordered)} work, "
          f"{len(waiting)} waiting) — order by {by}")
    for n in notes:
        print("sonic:", n)
    for w in writebacks:
        print("write-back:", w)
    for cf in conflicts:
        print("conflict -> reap:", cf["resource"])

    if top_changed or made:
        def b64sql(s):
            return ("convert_from(decode('%s','base64'),'UTF8')"
                    % b64.b64encode(s.encode()).decode())
        title = (f"HOURLY ORDER {hour.strftime('%Y-%m-%d %H:00')} "
                 "— priority resort")
        exists = sbos_common.pg_one(
            "SELECT count(*) FROM atlas.scattered_captures "
            "WHERE title = %s", (title,))
        if not exists:
            body = [f"Hourly priority resort {hour.isoformat()} "
                    f"(order: {by}). Top of the hour's order:"]
            for r in rows[:14]:
                body.append(f"{r[0]}. [{r[1]}] {r[4]}")
            if notes:
                body.append("Sonic adjustments: " + "; ".join(notes))
            if writebacks:
                body.append("Queue write-backs: "
                            + "; ".join(writebacks))
            if made:
                body.append("REAP arbitration enqueued: "
                            + ", ".join(f"{a} -> #{b}"
                                        for a, b in made))
            raw = "\n".join(body)
            context = ("Filed by the hourly priority resort "
                       "(Brian's ruling 2026-11-08: hourly work "
                       "first, then highest priority; uncompleted "
                       "items re-sorted every hour). Engine-queue "
                       "write-backs are logged in "
                       "successbrian_os.priority_order.")
            sql = ("insert into atlas.scattered_captures "
                   "(title, raw_text, context, status) values "
                   f"({b64sql(title)}, {b64sql(raw)}, "
                   f"{b64sql(context)}, 'raw') returning id")
            p = subprocess.run(
                ["psql", "-d", "ecosystem_central", "-t", "-A",
                 "-c", sql], capture_output=True, text=True,
                timeout=60)
            print("order filed as capture #",
                  (p.stdout or "").strip())
    return rows


def next_list():
    rows = sbos_common.pg_rows(
        "SELECT rank, block, source_type, source_id, title, score, "
        "sonic_note FROM successbrian_os.priority_order "
        "WHERE hour = (SELECT max(hour) FROM "
        "successbrian_os.priority_order) ORDER BY rank LIMIT 25")
    if not rows:
        print("no priority order yet — run: priority_pass.py resort")
        return
    for r in rows:
        note = f" — sonic: {r[6]}" if r[6] else ""
        print(f"{r[0]:>2}. [{r[1]}] {r[4]}{note}")


def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS" if cond else "FAIL"), name)
        ok = ok and cond

    sig = dict((s, h) for s, h in signals_for(
        "Invoice due by Friday — $250 renewal, Maria is waiting "
        "for a reply about GotBackup"))
    check("deadline signal fires", "deadline" in sig)
    check("money signal fires", "money" in sig)
    check("person_waiting signal fires", "person_waiting" in sig)
    check("goal_named signal fires", "goal_named" in sig)
    check("quiet text gets no signals",
          signals_for("a walk in the park") == [])
    fake = [{"source": "task", "id": i, "title": f"t{i}",
             "score": 60, "why": "x", "signals": []}
            for i in range(4)]
    cf = detect_conflicts(fake, dt.date.today())
    check("brian-time conflict detected",
          any(c["resource"] == "brian-time" for c in cf))
    check("hourly block has the five hourly jobs",
          len(HOURLY_JOBS) == 5)
    check("order table ddl names the order table",
          "priority_order" in ORDER_DDL)
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv):
    if argv and argv[0] == "selftest":
        return selftest()
    if argv and argv[0] == "stamp":
        r, n = stamp()
        print(f"stamps: {n} signals on {r} captures")
        return 0
    if argv and argv[0] == "rank":
        run(do_stamp=False)
        return 0
    if argv and argv[0] == "resort":
        resort()
        return 0
    if argv and argv[0] == "next":
        next_list()
        return 0
    run()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
