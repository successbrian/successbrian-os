#!/usr/bin/env python3
"""Packet assembly - the outstanding-packet standard for Einstein chewing.

Implements the deep dig's design (research_notes/
reap-packet-deep-dig-20261205/report.md, 2026-12-05): packet assembly
is a multi-step pipeline of written queue jobs, orchestrated by
tools/pm/discussion_chew_worker.py running as creator
'packet-assembly' (NOT 'sonic' - the coded CREATOR_SCOPE rule limits
a sonic creator to Morpheus/Penny jobs, and this pipeline needs
Sonic-tier jobs too).

  Step 1 FETCH (this module, executed as morpheus_queue jobs of kind
    'packet-fetch' by a registered engine_runner handler): one job
    per source class, returning provenance-carrying fragments plus
    explicit ABSENCE records (a named search that found nothing is
    data; it is never converted into an inferred negative).
  Step 2 RECONCILE (morpheus_queue kind 'packet-reconcile'):
    dedupe, conflict-pairing (both sides cited, never silently
    resolved), and LIVE-VERIFY of numeric claims against live
    tables - second-brain facts go stale (type specimen: SB 109767
    records lead_scraper.oliabo_leads at 4,911 rows; the live table
    counts ~1.09M).
  Step 3 SYNTHESIS is a Sonic 'chat' queue job owned by the worker;
    this module only supplies the fragment/citation rendering.
  Step 4 PACKETIZE is deterministic (worker-side): the 7-section
    package template from the dig, split into feeder-chain sections.

Fragment shape: {text, source, ref, date, authority, fclass}.
Citation rendering: [source - ref - date].
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
sys.path.insert(0, "/home/successbrian/successbrian-os/"
                    "second-brain-for-agents")
import sbos_common as S  # noqa: E402

CREATOR = "packet-assembly"
STANDARD = "outstanding-packet-v1 (reap-packet-deep-dig-20261205)"
NOISE_CATEGORIES = ("cron_expired", "stale")
BASE_CLASSES = ["sb_cluster", "rulings", "pm_history", "atlas"]

# ---------------------------------------------------------------- select
# Deterministic per-topic gather plan. Terms are the named queries;
# classes beyond the base four are added only where the topic's shape
# calls for them (dig section 3: gather by named queries, never by
# dumping stores). Entities are NAMED lookups only - people.people is
# 211M rows and is never scanned.

TOPIC_PLANS = {
    1: {"terms": ["specialist", "spin-up", "roster", "profile agents",
                  "candidate names"],
        "classes": []},
    2: {"terms": ["spin-up", "runner", "specialist", "task queue"],
        "classes": []},
    3: {"terms": ["openclaw", "meghan", "ceo agent", "gateway"],
        "classes": ["live_probe"]},
    4: {"terms": ["telegram", "altair", "adapter", "hermes"],
        "classes": ["live_probe"]},
    5: {"terms": ["meghan", "second brain", "telegram wiring"],
        "classes": []},
    6: {"terms": ["sonic", "memory", "worker sonic", "capacity"],
        "classes": ["calendar_capacity", "live_probe"]},
    7: {"terms": ["openclaw", "control ui", "gateway"],
        "classes": ["live_probe"]},
    8: {"terms": ["altair", "state.db", "state database"],
        "classes": ["live_probe"]},
    9: {"terms": ["running", "gateways", "cron", "workers"],
        "classes": ["live_probe"]},
    10: {"terms": ["dead code", "profiles", "cleanup"],
         "classes": []},
    11: {"terms": ["skills", "bannered", "deepseek"],
         "classes": ["desk_people"]},
    12: {"terms": ["salvaged skills", "skills library"],
         "classes": ["desk_people"]},
    13: {"terms": ["groq", "cloud lanes", "b.ai", "api key"],
         "classes": []},
    14: {"terms": ["snappy", "ack", "ready"],
         "classes": ["desk_people"]},
    15: {"terms": ["roadchat", "travel", "tunnel"],
         "classes": []},
    16: {"terms": ["snappy", "intakes", "monitoring"],
         "classes": ["desk_people"]},
    17: {"terms": ["edina", "oliabo", "warm leads", "deliverability"],
         "classes": ["desk_people"],
         "entities": ["Ken Wilson", "Tess Slagle",
                      "Cari Riis Stemmler", "Ruth Tongen"]},
    18: {"terms": ["dealsdesk", "pricing", "tesla t4", "flip score"],
         "classes": ["desk_people"]},
    19: {"terms": ["real estate", "buyers", "scoreboard"],
         "classes": []},
    20: {"terms": ["goal structure", "monetization", "revenue goals"],
         "classes": []},
    21: {"terms": ["deliverability", "email", "oliabo", "sending"],
         "classes": ["desk_people"]},
    22: {"terms": ["extraction", "bundles", "deleted profiles"],
         "classes": []},
    23: {"terms": ["candidate names", "deleted profiles", "roster"],
         "classes": []},
}


def topic_number(step_key):
    m = re.search(r"-d(\d+)-", step_key or "")
    return int(m.group(1)) if m else None


def plan_for(task):
    n = topic_number(task["step_key"])
    plan = dict(TOPIC_PLANS.get(n, {}))
    terms = list(plan.get("terms", []))
    if not terms:  # fallback: content words from the title
        words = re.findall(r"[a-z][a-z\-]{3,}",
                           (task["title"] or "").lower())
        terms = list(dict.fromkeys(words))[:4] or [task["title"]]
    classes = list(dict.fromkeys(BASE_CLASSES + plan.get("classes", [])))
    return {"topic": n, "terms": terms, "classes": classes,
            "entities": plan.get("entities", [])}


def frag(text, source, ref, date, authority, fclass):
    return {"text": " ".join(str(text or "").split()),
            "source": source, "ref": str(ref), "date": str(date),
            "authority": authority, "fclass": fclass}


def cite(f):
    return f"[{f['source']} - {f['ref']} - {f['date']}]"


def absence(store, terms, note=""):
    return {"store": store, "terms": terms,
            "note": note or "searched - not on record"}



def _rows(sql, params=None, dbname=None):
    """Dict rows via RealDictCursor (sbos_common.pg_rows returns
    tuples; the fetchers here are written against dict rows)."""
    import psycopg2.extras
    conn = S.connect(dbname=dbname)
    try:
        cur = conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def _one(sql, params=None, dbname=None):
    rows = _rows(sql, params, dbname)
    return rows[0] if rows else None

# ---------------------------------------------------------------- helpers

def _sb_client():
    try:
        from second_brain.second_brain import search as sb_search
        return sb_search
    except Exception:
        return None


def _sb_search(term, limit=8):
    """Second-brain cluster search via the maintained client, with a
    SQL fallback of the same semantics. Confidence/verification are
    carried as RECORDED labels (dig 6.4: never routed through the
    client's confidence enum)."""
    rows = []
    client = _sb_client()
    if client is not None:
        try:
            for field in ("topic", "content"):
                for r in client(term, match_field=field) or []:
                    if isinstance(r, dict):
                        rows.append(r)
        except Exception:
            rows = []
    if not rows:
        rows = _rows(
            "SELECT id, topic, category, content, confidence, "
            "verification, confirmed_at FROM altair.second_brain "
            "WHERE (topic ILIKE %s OR content ILIKE %s) "
            "AND category NOT IN ('cron_expired', 'stale') "
            "AND (expires_at IS NULL OR expires_at > now()) "
            "ORDER BY confirmed_at DESC LIMIT %s",
            (f"%{term}%", f"%{term}%", limit))
    out, seen = [], set()
    for r in rows:
        d = r if isinstance(r, dict) else dict(r)
        if d.get("category") in NOISE_CATEGORIES:
            continue
        if d.get("id") in seen:
            continue
        seen.add(d.get("id"))
        out.append(d)
    return out[:limit]


def _like(term):
    return f"%{term}%"


# ---------------------------------------------------------------- fetchers
# Each returns {"fragments": [...], "absences": [...]}.

def fetch_sb_cluster(task, spec):
    frags, abs = [], []
    cited = [s for s in (task["payload"].get("sources") or [])
             if str(s).startswith("second_brain:")]
    for src in cited:  # the cited seed id is always carried whole-ish
        sid = int(str(src).split(":")[1])
        row = _one(
            "SELECT id, topic, category, content, confidence, "
            "verification, confirmed_at FROM altair.second_brain "
            "WHERE id = %s", (sid,))
        if row:
            d = dict(row)
            frags.append(frag(
                S.trim_fact_whole(d["content"], 1400) or d["content"][:1400],
                "second_brain", d["id"],
                str(d["confirmed_at"])[:10],
                f"agent-recorded (confidence as recorded: "
                f"{d.get('confidence')}; verification: "
                f"{d.get('verification')})", "sb_cluster"))
    hits = 0
    for term in spec["terms"][:4]:
        for d in _sb_search(term):
            hits += 1
            if any(f["ref"] == str(d["id"]) for f in frags):
                continue
            frags.append(frag(
                S.trim_fact_whole(d["content"], 700)
                or d["content"][:700],
                "second_brain", d["id"],
                str(d.get("confirmed_at", ""))[:10],
                f"agent-recorded (confidence as recorded: "
                f"{d.get('confidence')}; verification: "
                f"{d.get('verification')})", "sb_cluster"))
    if hits == 0 and not frags:
        abs.append(absence("altair.second_brain",
                           ", ".join(spec["terms"][:4]),
                           "cluster search on topic terms - no rows"))
    return {"fragments": frags, "absences": abs}


def fetch_rulings(task, spec):
    frags, abs = [], []
    for term in spec["terms"][:3]:
        for r in _rows(
                "SELECT id, ruling, quote, ruled_on, subject FROM "
                "successbrian_os.ruling_census WHERE status = 'live' "
                "AND (subject ILIKE %s OR ruling ILIKE %s) LIMIT 4",
                (_like(term), _like(term))):
            d = dict(r)
            if any(f["ref"] == f"census-{d['id']}" for f in frags):
                continue
            frags.append(frag(
                d["ruling"] + (f" Quote: {d['quote']}" if d.get("quote")
                               else ""),
                "ruling_census", f"census-{d['id']}", d["ruled_on"],
                "Brian ruling (census, verbatim provenance)",
                "rulings"))
    tsq = " | ".join(spec["terms"][:3])
    rows = _rows(
        "SELECT id, decision_id, question, answer, answered_at FROM "
        "altair.brian_decisions WHERE invalidated_at IS NULL "
        "AND tsv @@ plainto_tsquery('english', %s) "
        "ORDER BY answered_at DESC LIMIT 5", (tsq,))
    for r in rows:
        d = dict(r)
        frags.append(frag(
            f"Q: {d['question']} A: {d['answer']}",
            "brian_decisions", d["decision_id"],
            str(d["answered_at"])[:10], "Brian ruling (Q&A register)",
            "rulings"))
    sup = _one(
        "SELECT count(*) AS n FROM altair.brian_decisions WHERE "
        "invalidated_at IS NOT NULL AND tsv @@ "
        "plainto_tsquery('english', %s)", (tsq,))
    if rows and sup and sup["n"]:
        abs.append(absence(
            "altair.brian_decisions", tsq,
            f"{sup['n']} superseded ruling(s) on these terms exist "
            "and were excluded per supersession"))
    if not rows:
        abs.append(absence("altair.brian_decisions", tsq,
                           "no live (unsuperseded) ruling matches"))
    for term in spec["terms"][:2]:
        for r in _rows(
                "SELECT id, topic, content, confirmed_at FROM "
                "altair.second_brain WHERE category = 'decision' "
                "AND (topic ILIKE %s OR content ILIKE %s) "
                "AND (expires_at IS NULL OR expires_at > now()) "
                "ORDER BY confirmed_at DESC LIMIT 3",
                (_like(term), _like(term))):
            d = dict(r)
            if any(f["ref"] == str(d["id"]) for f in frags):
                continue
            frags.append(frag(
                S.trim_fact_whole(d["content"], 600)
                or d["content"][:600],
                "second_brain(decision)", d["id"],
                str(d["confirmed_at"])[:10],
                "decision record (second brain)", "rulings"))
    return {"fragments": frags, "absences": abs}


def fetch_pm_history(task, spec):
    frags, abs = [], []
    for r in _rows(
            "SELECT d.id, d.decision, d.rationale, d.decided_by, "
            "d.created_at FROM successbrian_os.pm_decisions d "
            "JOIN successbrian_os.pm_steps s ON s.id = d.step_id "
            "WHERE s.payload->>'project_key' = %s ORDER BY d.id",
            (task["payload"].get("project_key", ""),)):
        d = dict(r)
        frags.append(frag(
            f"Decision by {d['decided_by']}: {d['decision']} "
            f"({d['rationale'] or ''})",
            "pm_decisions", d["id"], str(d["created_at"])[:10],
            "PM decision log", "pm_history"))
    for term in spec["terms"][:3]:
        for r in _rows(
                "SELECT id, title, ruling, ruled_at FROM "
                "successbrian_os.decision_queue WHERE status != "
                "'pending' AND title ILIKE %s LIMIT 4",
                (_like(term),)):
            d = dict(r)
            frags.append(frag(
                f"Ruled: {d['title']} -> {d['ruling']}",
                "decision_queue", d["id"], str(d["ruled_at"])[:10],
                "Brian ruling (decision queue)", "pm_history"))
    sibs = _rows(
        "SELECT id, title, payload->'einstein_prepared' IS NOT NULL "
        "AS prepared FROM successbrian_os.pm_steps WHERE "
        "payload->>'project_key' = %s AND id != %s ORDER BY id",
        (task["payload"].get("project_key", ""), task["id"]))
    if sibs:
        lines = "; ".join(
            f"pm_steps {dict(r)['id']}: {dict(r)['title'][:60]} "
            f"({'prepared' if dict(r)['prepared'] else 'open'})"
            for r in sibs[:8])
        frags.append(frag(
            "Sibling discussion tasks on this project: " + lines,
            "pm_steps", "siblings",
            datetime.now(timezone.utc).date().isoformat(),
            "ecosystem record", "pm_history"))
    return {"fragments": frags, "absences": abs}


def fetch_atlas(task, spec):
    frags, abs = [], []
    proj = _one(
        "SELECT node_key, name, summary FROM atlas.nodes WHERE "
        "node_key = 'proj:ecosystem-future-planning'")
    found = []
    for term in spec["terms"][:3]:
        for r in _rows(
                "SELECT node_key, node_type, name, summary FROM "
                "atlas.nodes WHERE name ILIKE %s OR summary ILIKE %s "
                "LIMIT 5", (_like(term), _like(term))):
            d = dict(r)
            if d["node_key"] not in [x["node_key"] for x in found]:
                found.append(d)
    for d in found[:6]:
        edges = _rows(
            "SELECT edge_type, from_node, to_node FROM atlas.edges "
            "WHERE from_node = %s OR to_node = %s LIMIT 6",
            (d["node_key"], d["node_key"]))
        etxt = "; ".join(
            f"{dict(e)['from_node']} -{dict(e)['edge_type']}-> "
            f"{dict(e)['to_node']}" for e in edges)
        frags.append(frag(
            f"Atlas node {d['name']} ({d['node_type']}): "
            f"{(d.get('summary') or '')[:400]} Edges: {etxt}",
            "atlas", d["node_key"],
            datetime.now(timezone.utc).date().isoformat(),
            "ecosystem graph", "atlas"))
    if proj and not found:
        abs.append(absence(
            "atlas", ", ".join(spec["terms"][:3]),
            "no topic nodes beyond the project node "
            "(proj:ecosystem-future-planning, 2 edges) - the graph "
            "has no neighborhood for this topic"))
    if proj:
        frags.append(frag(
            f"Project node: {proj['name']} - "
            f"{(proj['summary'] or '')[:300]}",
            "atlas", proj["node_key"],
            datetime.now(timezone.utc).date().isoformat(),
            "ecosystem graph", "atlas"))
    return {"fragments": frags, "absences": abs}


def fetch_calendar_capacity(task, spec):
    frags, abs = [], []
    for r in _rows(
            "SELECT title, start_at, event_type FROM "
            "life_calendar.events WHERE start_at > now() "
            "AND start_at < now() + interval '45 days' "
            "ORDER BY start_at LIMIT 8"):
        d = dict(r)
        frags.append(frag(
            f"{d['title']} ({d['event_type']}) at {d['start_at']}",
            "life_calendar", "events",
            datetime.now(timezone.utc).date().isoformat(),
            "calendar record", "calendar_capacity"))
    cap = _one(
        "SELECT * FROM successbrian_os.sonic_capacity_samples "
        "ORDER BY id DESC LIMIT 1")
    if cap:
        d = dict(cap)
        frags.append(frag(
            "Latest Sonic capacity sample: " + json.dumps(
                {k: str(v) for k, v in d.items()
                 if k not in ("id",)}, default=str)[:500],
            "sonic_capacity_samples", d.get("id", "latest"),
            datetime.now(timezone.utc).date().isoformat(),
            "measured live", "calendar_capacity"))
    return {"fragments": frags, "absences": abs}


def fetch_desk_people(task, spec):
    frags, abs = [], []
    n = spec.get("topic")
    for name in spec.get("entities", []):
        try:
            rows = _rows(
                "SELECT * FROM people.people WHERE "
                "(first_name || ' ' || last_name) ILIKE %s LIMIT 2",
                (name,), dbname="people_unified")
        except Exception:
            rows = []
        if rows:
            d = dict(rows[0])
            keep = {k: str(v)[:120] for k, v in d.items()
                    if v is not None and k in (
                        "first_name", "last_name", "primary_email",
                        "city", "state", "company", "title", "source",
                        "created_at")}
            frags.append(frag(
                f"Named record for {name}: {json.dumps(keep)}",
                "people.people", name,
                datetime.now(timezone.utc).date().isoformat(),
                "people store (named lookup)", "desk_people"))
        else:
            abs.append(absence("people.people", name,
                               "named lookup - no row on record"))
        try:
            agg = _one(
                "SELECT count(*) AS events, count(*) FILTER (WHERE "
                "et.event_type ILIKE '%%open%%') AS opens FROM "
                "people.email_tracking et JOIN people.people p "
                "ON p.id = et.person_id WHERE "
                "(p.first_name || ' ' || p.last_name) ILIKE %s",
                (name,), dbname="people_unified")
        except Exception:
            agg = None
        if agg:
            frags.append(frag(
                f"email_tracking for {name}: {agg['events']} events, "
                f"{agg['opens']} opens (live aggregate)",
                "people.email_tracking", name,
                datetime.now(timezone.utc).date().isoformat(),
                "measured live", "desk_people"))
    if n == 18:
        for r in _rows(
                "SELECT * FROM dealsdesk.market_prices WHERE "
                "item_name ILIKE '%T4%' OR item_name ILIKE "
                "'%Tesla%' LIMIT 5"):
            d = dict(r)
            frags.append(frag(
                "dealsdesk.market_prices: " + json.dumps(
                    {k: str(v)[:100] for k, v in d.items()},
                    default=str)[:600],
                "dealsdesk.market_prices", d.get("id", "?"),
                str(d.get("updated_at", ""))[:10],
                "desk live price state", "desk_people"))
    if n == 16:
        for st, cnt in _rows(
                "SELECT status, count(*) AS n FROM "
                "successbrian_os.snappy_intakes GROUP BY status"):
            frags.append(frag(
                f"snappy_intakes status {st}: {cnt} rows (live)",
                "snappy_intakes", "counts",
                datetime.now(timezone.utc).date().isoformat(),
                "measured live", "desk_people"))
    if n == 21:
        agg = _one(
            "SELECT count(*) AS total FROM lead_scraper.oliabo_leads")
        if agg:
            frags.append(frag(
                f"lead_scraper.oliabo_leads live count: "
                f"{agg['total']} rows",
                "lead_scraper.oliabo_leads", "live-count",
                datetime.now(timezone.utc).date().isoformat(),
                "measured live", "desk_people"))
    return {"fragments": frags, "absences": abs}


PROBE_COMMANDS = {
    6: [("memory", "free -m | head -3"),
        ("swap", "grep -E 'SwapTotal|SwapFree|MemAvailable' "
                 "/proc/meminfo"),
        ("llama-servers", "ps -eo args | grep '[l]lama-server' | "
                          "cut -c1-220 | head -6")],
    7: [("openclaw-units", "systemctl --user list-units --all | "
                           "grep -i openclaw | head -4"),
        ("openclaw-auth-flags", "grep -o 'allowInsecureAuth[^,]*\\|"
                                "dangerouslyDisableDeviceAuth[^,]*' "
                                "~/.openclaw/openclaw.json | head -4")],
    8: [("altair-state-db", "find ~/.hermes/profiles/altair -name "
                            "'state.db' -exec du -h {} \\; 2>/dev/null "
                            "| head -3")],
    3: [("openclaw-units", "systemctl --user list-units --all | "
                           "grep -i openclaw | head -4")],
    4: [("hermes-gateway", "systemctl --user list-units --all | "
                           "grep -i hermes | head -5")],
    9: [("running-units", "systemctl --user list-units --type=service "
                          "--state=running | wc -l"),
        ("load", "cat /proc/loadavg")],
}


def fetch_live_probe(task, spec):
    frags, abs = [], []
    cmds = PROBE_COMMANDS.get(spec.get("topic"), [])
    if not cmds:
        abs.append(absence("live_probe", task["step_key"],
                           "no probe registered for this topic"))
        return {"fragments": frags, "absences": abs}
    for label, cmd in cmds:
        try:
            out = subprocess.run(cmd, shell=True, capture_output=True,
                                 text=True, timeout=25).stdout.strip()
        except Exception as e:
            out = f"probe failed: {e}"
        frags.append(frag(
            f"Live probe {label} (measured "
            f"{datetime.now(timezone.utc).isoformat(timespec='seconds')}"
            f"): {out[:600]}",
            "live_probe", label,
            datetime.now(timezone.utc).date().isoformat(),
            "measured live", "live_probe"))
    return {"fragments": frags, "absences": abs}


FETCHERS = {
    "sb_cluster": fetch_sb_cluster,
    "rulings": fetch_rulings,
    "pm_history": fetch_pm_history,
    "atlas": fetch_atlas,
    "calendar_capacity": fetch_calendar_capacity,
    "desk_people": fetch_desk_people,
    "live_probe": fetch_live_probe,
}


STAGING_DDL = (
    "CREATE TABLE IF NOT EXISTS successbrian_os.packet_staging "
    "(run_id text NOT NULL, step_id int NOT NULL, kind text NOT NULL, "
    "data jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT "
    "now(), PRIMARY KEY (run_id, kind))")


def write_staging(run_id, step_id, kind, data):
    """Fragments travel through the staging table, not the job
    result: engine_job_finish truncates results at 20,000 chars,
    which silently corrupted a 33-fragment reconcile result during
    the first live run (2026-12-05). The dig's design already names
    this home: fragments land 'into the run's staging'."""
    S.pg_exec(STAGING_DDL)
    S.pg_exec(
        "INSERT INTO successbrian_os.packet_staging "
        "(run_id, step_id, kind, data) VALUES (%s, %s, %s, %s::jsonb) "
        "ON CONFLICT (run_id, kind) DO UPDATE SET data = "
        "EXCLUDED.data, created_at = now()",
        (run_id, step_id, kind, json.dumps(data)))


def read_staging(run_id, kind):
    try:
        row = _one(
            "SELECT data FROM successbrian_os.packet_staging "
            "WHERE run_id = %s AND kind = %s", (run_id, kind))
    except Exception:
        return None
    if not row:
        return None
    data = row["data"]
    return json.loads(data) if isinstance(data, str) else data


def run_fetch(payload):
    """engine_runner handler body for kind 'packet-fetch'. Writes
    fragments to the run's staging; the job result carries only
    counts + absences (small enough for the 20K result cap)."""
    task = payload["task"]
    spec = payload["spec"]
    fclass = payload["fclass"]
    fn = FETCHERS[fclass]
    try:
        out = fn(task, spec)
    except Exception as e:
        out = {"fragments": [],
               "absences": [absence(fclass, spec.get("terms", []),
                                    f"fetch failed: {e}")]}
    run_id = payload.get("run_id")
    if run_id:
        write_staging(run_id, task["id"], f"fetch:{fclass}", out)
    return {"fclass": fclass, "fragments": len(out["fragments"]),
            "absences": out["absences"], "staged": bool(run_id)}


# ---------------------------------------------------------------- reconcile

VERIFY_TABLES = {
    # table name (as written in fragments) -> (sql, label)
    "lead_scraper.oliabo_leads":
        ("SELECT count(*) AS n FROM lead_scraper.oliabo_leads",
         "live row count"),
}


def run_reconcile(payload):
    """engine_runner handler body for kind 'packet-reconcile'.
    Dedupe (same fact, two citations -> one fragment), conflict-pair
    numeric claims that disagree with a live count, pass absences
    through untouched. Input comes from the run's staging when a
    run_id is given (the live path); the result is staged too, and
    the job result carries counts only."""
    if payload.get("run_id"):
        frags, absences = [], []
        for kind in payload.get("fetch_kinds", []):
            staged = read_staging(payload["run_id"], f"fetch:{kind}")
            if staged:
                frags += staged.get("fragments") or []
                absences += staged.get("absences") or []
        payload = {**payload, "fragments": frags,
                   "absences": absences}
    frags = payload["fragments"]
    conflicts = list(payload.get("conflicts", []))
    verified = []
    seen, out = {}, []
    for f in frags:
        key = re.sub(r"\W+", " ", f["text"].lower())[:160]
        if key in seen:
            seen[key]["also"] = (seen[key].get("also", []) +
                                 [cite(f)])
            continue
        seen[key] = f
        out.append(f)
    for tname, (sql, label) in VERIFY_TABLES.items():
        claimants = [f for f in out if tname in f["text"]]
        if not claimants:
            continue
        try:
            live = _one(sql)["n"]
        except Exception:
            continue
        verified.append(f"{tname}: {label} = {live} (measured "
                        f"{datetime.now(timezone.utc).date().isoformat()})")
        for f in claimants:
            m = re.search(r"([\d][\d,]{2,})\s*(rows|leads|entries)",
                          f["text"])
            if m:
                claimed = int(m.group(1).replace(",", ""))
                if claimed and abs(claimed - live) / max(live, 1) > 0.05:
                    conflicts.append({
                        "a_text": f["text"][:400], "a_cite": cite(f),
                        "b_text": f"{tname} {label} is {live} rows "
                                  f"(live count, measured today)",
                        "b_cite": f"[live - {tname} - "
                                  f"{datetime.now(timezone.utc).date().isoformat()}]",
                        "note": "Numeric claim in the record disagrees "
                                "with the live table - both sides "
                                "carried; neither silently preferred."})
    result = {"fragments": out, "conflicts": conflicts,
              "verified": verified,
              "absences": payload.get("absences", [])}
    if payload.get("run_id"):
        write_staging(payload["run_id"], payload.get("step_id", 0),
                      "reconciled", result)
        return {"fragments": len(out), "conflicts": len(conflicts),
                "verified": verified, "staged": True}
    return result


def selftest():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    task = {"id": 17224, "step_key": "ecosystem-future-planning-d17-"
            "edina-warm-leads", "title": "The four warm Edina leads",
            "payload": {"project_key": "ecosystem-future-planning",
                        "sources": ["second_brain:109767"]}}
    plan = plan_for(task)
    check("plan: base classes + desk_people for d17",
          "sb_cluster" in plan["classes"]
          and "desk_people" in plan["classes"]
          and len(plan["entities"]) == 4)
    check("plan: d06 gets capacity + probe",
          "calendar_capacity" in plan_for(
              {"step_key": "x-d06-y", "title": "t", "payload": {}})
          ["classes"])
    f1 = frag("lead_scraper.oliabo_leads 4,911 rows after purge.",
              "second_brain", 109767, "2026-12-05", "agent-recorded",
              "sb_cluster")
    rec = run_reconcile({"fragments": [f1, dict(f1)], "absences": []})
    check("reconcile dedupes repeat citations",
          len(rec["fragments"]) == 1
          and rec["fragments"][0].get("also"))
    check("reconcile live-verifies the oliabo count into a conflict",
          len(rec["conflicts"]) == 1
          and "4,911" in rec["conflicts"][0]["a_text"])
    check("citation renders source/ref/date",
          cite(f1) == "[second_brain - 109767 - 2026-12-05]")
    write_staging("selftest-run", 0, "fetch:sb_cluster",
                  {"fragments": [f1], "absences": []})
    staged = read_staging("selftest-run", "fetch:sb_cluster")
    check("staging round-trips fragments whole",
          staged and staged["fragments"][0]["text"] == f1["text"])
    S.pg_exec("DELETE FROM successbrian_os.packet_staging "
              "WHERE run_id = 'selftest-run'")
    failed = [n for n, ok in checks if not ok]
    print(f"packet_assembly selftest: "
          f"{len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(selftest())
    print("packet_assembly.py - library for the chew worker / "
          "engine_runner handlers; run with 'selftest'")
