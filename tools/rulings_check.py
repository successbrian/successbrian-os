#!/usr/bin/env python3
"""rulings_check.py — Brian 2026-12-14: "things that are rules, should go
into a rulings table -- and everything frequently checked against the
big list of rules !!"

The census table existed and a 30-min sweep existed, but 23 of 43 rows
were status=manual and the sweep SKIPPED them, and the landing-shape
rule was never in the table at all. This runner closes that:

- evaluates EVERY ruling_census row: QA-probe rows via pm_project_checks
  last_status/freshness; predicate rows via mechanical checks below;
  the rest counted honestly as judge-review (weekly Sonic/Einstein item),
  never faked green;
- violations land in successbrian_os.ruling_violations, deduped
  (one open row per ruling+key), auto-closed when the check passes;
- one Intel Bridge capture per CHANGED violation set, depth system_self;
- pulse to clerk_checkins (Lyra) + worker_heartbeats every run.

Modes: run | dry-run | selftest. Exit 0 on completed run.
"""
import hashlib, json, os, re, sys
sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools"))
import sbos_common

def q(sql, params=None, db=None):
    return sbos_common.pg_rows(sql, params, dbname=db) if db else sbos_common.pg_rows(sql, params)

# ---- mechanical predicates: subject-key -> (fn) returns (ok, evidence)
def p_landing_shape():
    r = q("SELECT count(*), count(*) FILTER (WHERE expires_at>now() OR expires_at IS NULL),"
          " count(*) FILTER (WHERE (expires_at>now() OR expires_at IS NULL) AND length(content)>4000),"
          " count(*) FILTER (WHERE category LIKE 'cron_expired%%' OR category LIKE 'lyra-issue%%')"
          " FROM altair.second_brain")[0]
    total, live, longf, noise = [int(x) for x in r]
    ev = (f"total={total} live={live} long_form_live={longf} ({100*longf/max(live,1):.1f}% of live) "
          f"monitoring_noise_total={noise} ({100*noise/max(total,1):.1f}% of table) thresholds long<=5% noise<=10%")
    return (longf <= 0.05*live and noise <= 0.10*total), ev

def p_outbound_off():
    r = q("SELECT enabled FROM successbrian_os.outbound_control WHERE key='outbound_email_master'")
    return (r and str(r[0][0]).lower() in ("f","false")), f"outbound_email_master enabled={r[0][0] if r else 'MISSING'}"

def p_measuring_words():
    path = os.path.expanduser("~/successbrian-os/tools/pm/state/TALK_LIST.md")
    if not os.path.exists(path): return False, "TALK_LIST.md missing"
    text = open(path, errors="ignore").read().lower()
    hits = [w for w in ("cheap","cheapest","expensive","bargain","steal","overpriced") if re.search(r"\b"+w+r"\b", text)]
    return (not hits), f"judging words in talk list: {hits or 'none'}"

def p_one_companies():
    rows = q("SELECT table_schema||'.'||table_name FROM information_schema.tables WHERE table_name LIKE '%%compan%%'", db="people_unified")
    names = {r[0] for r in rows}
    ok = "people.companies" in names and not any(n.endswith("mlm_companies") or n.endswith("industry_companies") for n in names)
    return ok, f"people_unified company tables: {sorted(names)}"

def p_assets_not_programs():
    r = q("SELECT (SELECT count(*) FROM atlas.nodes WHERE node_type='marketing_asset'),"
          " (SELECT count(*) FROM atlas.edges WHERE edge_type IN ('markets','captures_for'))")[0]
    return int(r[0]) > 0 and int(r[1]) > 0, f"marketing_asset nodes={r[0]} markets/captures_for edges={r[1]}"

def p_meghan_poll_off():
    path = os.path.expanduser("~/.openclaw/openclaw.json")
    try: every = re.findall(r'"every"\s*:\s*"([^"]*)"', open(path).read())
    except Exception as e: return False, f"openclaw.json unreadable: {e}"
    return ("0m" in every), f"gateway heartbeat every={every}"

def p_talk_list():
    r = q("SELECT last_status, extract(epoch FROM now()-last_run_at)/60 FROM successbrian_os.pm_project_checks WHERE id=941")
    if not r: return False, "QA941 missing"
    return r[0][0] == "pass" and float(r[0][1]) < 60, f"QA941 status={r[0][0]} age_min={float(r[0][1]):.0f}"

def p_ownership_guard():
    p = os.path.expanduser("~/successbrian-os/tools/ownership_guard.py")
    return os.path.exists(p), f"ownership_guard.py exists={os.path.exists(p)}"

def p_second_brain_health_qa():
    r = q("SELECT last_status FROM successbrian_os.pm_project_checks WHERE check_key='second-brain-health-measured'")
    return bool(r) and r[0][0] == "pass", f"second-brain-health QA status={r[0][0] if r else 'MISSING'}"

def p_rulings_frequent():
    r = q("SELECT extract(epoch FROM now()-last_heartbeat)/60 FROM successbrian_os.worker_heartbeats WHERE worker_name='rulings-check'")
    if not r: return False, "rulings-check heartbeat missing (first run pending)"
    return float(r[0][0]) < 90, f"rulings-check heartbeat age_min={float(r[0][0]):.0f} cadence=30m"

# Approved-law predicates: law_predicate key -> fn. Draft laws never change
# checking; only law_status='approved' activates the law predicate (Brian
# 2026-12-14: best words become law only with his approval, per law).
LAW_PREDICATES = {
    "landing_shape": p_landing_shape,
    "second_brain_health": p_second_brain_health_qa,
    "outbound_off": p_outbound_off,
    "rulings_frequent": p_rulings_frequent,
    "measuring_words": p_measuring_words,
    "one_companies": p_one_companies,
    "assets_not_programs": p_assets_not_programs,
    "meghan_poll_off": p_meghan_poll_off,
    "talk_list": p_talk_list,
    "ownership_guard": p_ownership_guard,
}

PREDICATES = {
    "rulings frequently checked": p_rulings_frequent,
    "landing shape facts postgres long anythingllm": p_landing_shape,
    "outbound email master switch": p_outbound_off,
    "measuring words not judging words": p_measuring_words,
    "one companies table alive dead split": p_one_companies,
    "assets are not programs": p_assets_not_programs,
    "meghan gateway poll off coded heartbeat": p_meghan_poll_off,
    "one talk list never renumbered": p_talk_list,
    "ownership only by Brian statement": p_ownership_guard,
    "second brain health measured daily": p_second_brain_health_qa,
}

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.ruling_violations (
  id serial PRIMARY KEY, ruling_id int NOT NULL,
  violation_key text NOT NULL, status text NOT NULL DEFAULT 'open',
  evidence text, first_seen timestamptz NOT NULL DEFAULT now(),
  last_seen timestamptz NOT NULL DEFAULT now(), closed_at timestamptz,
  capture_id int, UNIQUE(ruling_id, violation_key, status));
"""

def evaluate():
    rows = q("SELECT c.id,c.ruling,c.subject,c.status,c.qa_check_id,q.check_key,q.last_status,"
             " extract(epoch FROM now()-q.last_run_at)/3600,c.law_status,c.law_predicate"
             " FROM successbrian_os.ruling_census c"
             " LEFT JOIN successbrian_os.pm_project_checks q ON q.id=c.qa_check_id ORDER BY c.id")
    results = []  # (ruling_id, subject, verdict pass|violation|judge, evidence)
    for cid, ruling, subject, status, qa_id, check_key, last_status, age_h, law_status, law_pred in rows:
        pred = None
        if law_status == "approved" and law_pred in LAW_PREDICATES:
            pred = LAW_PREDICATES[law_pred]  # approved law text drives the checker
        else:
            pred = PREDICATES.get(subject)  # draft law: checking unchanged
        if pred:
            try: ok, ev = pred()
            except Exception as e: ok, ev = False, f"predicate error: {e}"
            results.append((cid, subject, "pass" if ok else "violation", ev))
        elif qa_id:
            if last_status == "fail": results.append((cid, subject, "violation", f"probe {check_key} FAILING"))
            elif age_h is None or float(age_h) > 48: results.append((cid, subject, "violation", f"probe {check_key} stale age_h={age_h}"))
            else: results.append((cid, subject, "pass", f"probe {check_key} {last_status} age_h={float(age_h):.1f}"))
        else:
            results.append((cid, subject, "judge", "no mechanical signal; weekly judge review"))
    return results

def run(dry=False):
    sbos_common.pg_exec(DDL)
    results = evaluate()
    viol = [r for r in results if r[2] == "violation"]
    judge = [r for r in results if r[2] == "judge"]
    passed = [r for r in results if r[2] == "pass"]
    summary = (f"rulings {len(results)}: pass {len(passed)}, violations {len(viol)}, "
               f"judge-review {len(judge)}")
    print("RULINGS_CHECK_OK " + summary)
    for cid, subj, verdict, ev in results:
        if verdict != "pass": print(f"  [{verdict}] #{cid} {subj}: {ev}")
    if dry: return 0
    # dedupe violations, auto-close fixed
    open_keys = set()
    for cid, subj, verdict, ev in viol:
        key = hashlib.sha256(subj.encode()).hexdigest()[:16]; open_keys.add((cid, key))
        sbos_common.pg_exec(
            "INSERT INTO successbrian_os.ruling_violations (ruling_id,violation_key,evidence)"
            " VALUES (%s,%s,%s) ON CONFLICT (ruling_id,violation_key,status)"
            " DO UPDATE SET last_seen=now(), evidence=EXCLUDED.evidence", (cid, key, ev))
    for vid, cid, key in q("SELECT id,ruling_id,violation_key FROM successbrian_os.ruling_violations WHERE status='open'"):
        if (int(cid), key) not in open_keys:
            sbos_common.pg_exec("UPDATE successbrian_os.ruling_violations SET status='closed',closed_at=now() WHERE id=%s", (vid,))
    # capture on changed violation set
    digest = hashlib.sha256(json.dumps(sorted([f"{c}:{s}" for c,s,_,_ in viol])).encode()).hexdigest()
    state_f = os.path.expanduser("~/logs/.rulings_check_state.json")
    state = json.load(open(state_f)) if os.path.exists(state_f) else {}
    if viol and state.get("hash") != digest:
        body = "\n".join(f"VIOLATION ruling #{c} {s}: {ev}" for c,s,_,ev in viol)
        sbos_common.pg_exec(
            "INSERT INTO atlas.scattered_captures (title,raw_text,context,depth) VALUES (%s,%s,%s,'system_self')",
            ("RULINGS CHECK — violations", body,
             "Filed by tools/rulings_check.py (Brian 2026-12-14: rules frequently checked against the big list). "
             "Deduped in successbrian_os.ruling_violations; auto-closes when fixed. system_self unless Brian ruling needed."))
    json.dump({"hash": digest if viol else None}, open(state_f, "w"))
    sbos_common.pg_exec("INSERT INTO successbrian_os.clerk_checkins (source,message) VALUES ('rulings-check',%s)", (summary,))
    sbos_common.pg_exec(
        "INSERT INTO successbrian_os.worker_heartbeats (worker_name,last_heartbeat,last_status,is_important,last_run_output)"
        " VALUES ('rulings-check',now(),'ok',true,%s) ON CONFLICT (worker_name) DO UPDATE SET"
        " last_heartbeat=now(),last_status='ok',last_run_output=EXCLUDED.last_run_output", (summary,))
    return 0

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    if mode == "selftest":
        r = evaluate(); assert r, "no rulings"
        print(f"SELFTEST PASS rulings={len(r)} predicates={len(PREDICATES)}")
    elif mode == "dry-run": sys.exit(run(dry=True))
    else: sys.exit(run())
