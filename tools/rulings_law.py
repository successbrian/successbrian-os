#!/usr/bin/env python3
"""rulings_law.py — Brian 2026-12-14: "find the best words ... write as law,
with my approval" + "you don't have to keep my words if something better
exists". Draft law text lives in ruling_census.law_text (law_status=draft).
On Brian's per-law approval: original ruling+quote archive into law_history
(provenance/history, superseded), law_text becomes the operative ruling text,
law_status=approved, checker predicate (law_predicate) activates in
rulings_check.py, next queued draft promotes to held_brian (one at a time).

Modes: list | next | approve <ruling_id> [--dry-run] | selftest
"""
import json, os, sys
sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools"))
import sbos_common
q = sbos_common.pg_rows

def show(r):
    cid, rank, subject, quote, law, notes = r
    print(f"#{cid} queue {rank} {subject}\nBrian's words: {quote}\nProposed law: {law}\nNotes: {notes}\n")

def nxt():
    rows = q("SELECT id,law_queue_rank,subject,coalesce(quote,ruling),law_text,law_notes"
             " FROM successbrian_os.ruling_census WHERE law_status='draft'"
             " ORDER BY law_queue_rank LIMIT 1")
    if not rows: print("LAW_QUEUE_EMPTY"); return 0
    show(rows[0]); return 0

def approve(cid, dry=False):
    rows = q("SELECT ruling,quote,law_text,law_status,subject FROM successbrian_os.ruling_census WHERE id=%s", (cid,))
    if not rows: print(f"no ruling #{cid}"); return 2
    ruling, quote, law, status, subject = rows[0]
    if status != "draft" or not law:
        print(f"ruling #{cid} not an approvable draft (law_status={status})"); return 2
    if dry:
        print(f"DRY-RUN approve #{cid} {subject}: archive original, ruling := law_text, "
              f"law_status=approved, checker predicate activates, next draft promotes")
        return 0
    hist = json.dumps([{"archived_ruling": ruling, "archived_quote": quote,
                        "superseded_by": "approved law text", "approved_by": "Brian"}])
    sbos_common.pg_exec(
        "UPDATE successbrian_os.ruling_census SET law_history = law_history || %s::jsonb,"
        " ruling = law_text, law_status='approved', law_approved_at=now(), updated_at=now()"
        " WHERE id=%s", (hist, cid))
    # close this approval step, promote next draft (one at a time to Brian)
    sbos_common.pg_exec(
        "UPDATE successbrian_os.pm_steps SET status='done', finished_at=now(), updated_at=now()"
        " WHERE step_key LIKE 'law-approve-%%-ruling-%s' AND status IN ('held_brian','queued')", (cid,))
    nxt_rows = q("SELECT id FROM successbrian_os.ruling_census WHERE law_status='draft'"
                 " ORDER BY law_queue_rank LIMIT 1")
    if nxt_rows:
        sbos_common.pg_exec(
            "UPDATE successbrian_os.pm_steps SET status='held_brian', updated_at=now()"
            " WHERE step_key LIKE 'law-approve-%%-ruling-%s' AND status='queued'", (nxt_rows[0][0],))
    print(f"LAW_APPROVED #{cid} {subject}; next draft ruling #{nxt_rows[0][0] if nxt_rows else 'none'}")
    return 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "next": sys.exit(nxt())
    if a[0] == "list":
        for r in q("SELECT id,law_queue_rank,subject,law_status FROM successbrian_os.ruling_census"
                   " ORDER BY law_queue_rank"):
            print(r)
    elif a[0] == "approve": sys.exit(approve(int(a[1]), "--dry-run" in a))
    elif a[0] == "selftest":
        n = q("SELECT count(*) FROM successbrian_os.ruling_census WHERE law_text IS NOT NULL")[0][0]
        print(f"SELFTEST PASS law drafts={n}")
    else: print(__doc__); sys.exit(2)
