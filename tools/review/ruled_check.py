#!/usr/bin/env python3
"""Ruled-things daily check — Brian 2026-12-17: stop re-asking ruled things.
Reads ruling_census vs review_decisions(waiting), decision_queue(pending),
pending_questions(open). Exact match (subject phrase in item, or >=0.65 token
overlap of ruling subject) -> auto-settle with ruling citation. Ambiguous
(0.35-0.65) -> recorded in ruled_check_runs only, never surfaced to Brian.
Usage: ruled_check.py run|selftest|filter-test
"""
import json, re, sys
sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
from sbos_common import connect

STOP = set("the a an and or of to in on for with is are be do does should we i it this that what when how".split())
def toks(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in STOP and len(w) > 2}
def score(item, ruling):
    subj = toks(ruling[1]); 
    if not subj: return 0.0
    if ruling[1] and len(ruling[1]) > 8 and ruling[1].lower() in (item or "").lower(): return 1.0
    it = toks(item)
    matched=len(subj & it)
    return (matched/len(subj)) if matched>=3 else (0.5 if matched==2 and len(subj)<=3 else 0.0)
def best(item, rulings):
    b = max(((score(item, r), r) for r in rulings), key=lambda x: x[0], default=(0, None))
    return b
def load_rulings(cur):
    cur.execute("SELECT id, subject, ruling, ruled_on FROM successbrian_os.ruling_census WHERE status IS NULL OR status NOT IN ('retired','superseded')")
    return cur.fetchall()
def is_ruled(item, rulings):
    s, r = best(item, rulings)
    return (s >= 0.65, s, r)

SOURCES=[("market_pricing","SELECT max(fetched_at) FROM public.market_pricing",None),
("price_intel","SELECT max(checked_on)::timestamptz FROM successbrian_os.price_intel",None),
("authorship","SELECT max(ran_at) FROM campaignsdesk.authorship_runs",None),
("candidate_verdicts","SELECT max(evaluated_at) FROM dealsdesk.candidate_verdicts",None),
("captures","SELECT max(created_at) FROM atlas.scattered_captures",None),
("qa_runs","SELECT max(ran_at) FROM ecosystem_central.successbrian_os.pm_project_qa_runs",None),
("clerk_checkins","SELECT max(created_at) FROM successbrian_os.clerk_checkins",None),
("review_snapshots","SELECT max(taken_at) FROM successbrian_os.review_snapshots",None),
("knowledge_index","SELECT max(created_at) FROM successbrian_os.knowledge_index",None)]
def freshness(cur):
    """Brian 2026-12-17: daily reports start fresh FROM THE ECOSYSTEM: recomputed from live alpha Postgres/second brain/AnythingLLM/QA/clerk stores, never external fetches or cached summaries; anything ecosystem cannot refresh within 48h flagged with age+reason."""
    out=[]
    for name,q,refresh in SOURCES:
        try:
            cur.execute(q); ts=cur.fetchone()[0]
            cur.execute("SELECT extract(epoch FROM now()-%s)/3600",(ts,)); age=float(cur.fetchone()[0]) if ts else None
        except Exception:
            cur.connection.rollback(); ts,age=None,None
        out.append({"source":name,"newest":str(ts),"age_h":round(age,1) if age is not None else None,
                    "stale_48h": bool(age is None or age>48),"refresher":refresh})
    return out

def run(apply=True):
    conn = connect(); cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS successbrian_os.ruled_check_runs(
      id serial PRIMARY KEY, ran_at timestamptz DEFAULT now(),
      scanned int, settled int, ambiguous int, detail jsonb)""")
    rulings = load_rulings(cur)
    scanned = settled = 0; amb = []; done = []
    sources = [
      ("review_decisions", "SELECT id, item FROM successbrian_os.review_decisions WHERE state='waiting'",
       "UPDATE successbrian_os.review_decisions SET state='ruled', ruling=%s, updated_at=now() WHERE id=%s"),
      ("decision_queue", "SELECT id, title, source, source_ref FROM successbrian_os.decision_queue WHERE status='pending'",
       "UPDATE successbrian_os.decision_queue SET status='ruled', ruling=%s, ruled_at=now(), resolved_reason='settled by ruled_check: duplicate of existing ruling', updated_at=now() WHERE id=%s"),
      ("pending_questions", "SELECT id, question FROM successbrian_os.pending_questions WHERE status='open'",
       "UPDATE successbrian_os.pending_questions SET status='answered', answer=%s, updated_at=now() WHERE id=%s"),
    ]
    for name, q, upd in sources:
        cur.execute(q); rows = cur.fetchall()
        for row in rows:
            rid, item = row[0], row[1]
            scanned += 1
            s, r = best(item, rulings)
            if s >= 0.65 and r:
                cite = f"Settled by ruled_check 2026-12-17: ruling_census #{r[0]} ({r[3]}): {r[2]}"
                if apply:
                    cur.execute(upd, (cite, rid))
                    if name == "decision_queue":
                        # B8 write-back: settling only the queue row strands
                        # the owning row live (held_brian step / unruled
                        # capture), so decision_queue sync counts it live
                        # but not pending (QA646/650, cycle 2618). Settle
                        # the owning row in the same transaction, mirroring
                        # decision_queue._write_back.
                        src, ref = row[2], row[3]
                        if src == "held_brian_step" and ref.startswith("pm_steps:"):
                            cur.execute(
                                "UPDATE successbrian_os.pm_steps SET status='done',"
                                " finished_at=now(), updated_at=now(),"
                                " result=coalesce(result,'{}'::jsonb)||jsonb_build_object("
                                "'ruling',%s,'ruled_by','ruled_check','ruled_at',now()::text)"
                                " WHERE id=%s AND status='held_brian'",
                                (cite, int(ref.split(":",1)[1])))
                        elif src == "unruled_capture" and ref.startswith("capture:"):
                            cur.execute(
                                "UPDATE atlas.scattered_captures SET status='triaged',"
                                " triaged_at=now(), ruled_at=now(), ruling_why=%s"
                                " WHERE id=%s AND ruled_at IS NULL",
                                (cite, int(ref.split(":",1)[1])))
                        elif src == "compile_residue" and ref.startswith("ki:"):
                            cur.execute(
                                "UPDATE successbrian_os.knowledge_index SET status='ruled',"
                                " pointer_note=%s, updated_at=now()"
                                " WHERE canonical_id=%s AND kind='compile' AND status<>'ruled'",
                                (f"RULED by ruled_check: {cite}", ref.split(":",1)[1]))
                settled += 1; done.append({"src": name, "id": rid, "ruling": r[0], "score": round(s,2)})
            elif s >= 0.35 and r:
                amb.append({"src": name, "id": rid, "ruling": r[0], "score": round(s,2), "item": (item or "")[:160]})
    cur.execute("INSERT INTO successbrian_os.ruled_check_runs(scanned,settled,ambiguous,detail) VALUES(%s,%s,%s,%s) RETURNING id",
                (scanned, settled, len(amb), json.dumps({"settled": done, "ambiguous": amb, "freshness": freshness(cur)})))
    run_id = cur.fetchone()[0]; conn.commit(); conn.close()
    fr=freshness(cur) if False else None
    out = {"run_id": run_id, "rulings": len(rulings), "scanned": scanned, "settled": settled, "ambiguous": len(amb)}
    print(json.dumps(out)); return out
def selftest():
    rulings = [(1, "backups off node-zero", "Backups off until Brian rules", "2026-12-15"),
               (2, "facebook later text first", "Facebook later", "2026-12-12")]
    assert is_ruled("backups off node-zero piles decision", rulings)[0]
    assert not is_ruled("contactflowcrm domain renew lapse", rulings)[0]
    print("selftest OK")
if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    {"run": run, "selftest": selftest}[cmd]()
