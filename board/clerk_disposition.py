#!/usr/bin/env python3
"""clerk_disposition — the clerk's disposition pass for triaged captures.

Brian (2026-12-07 20:42 CST): "the system needs to stop stamping it
as me needing to decide." And 20:43: "do it."

The fault this closes (examination, 2026-12-07,
~/workspace/builds/disposition-examination-2026-12-07/REPORT.md):
triage (scattered_brain.py + verdict_applier.py) renders a
disposition verdict on every capture — the `recommendation` field —
and the system's own `depth` field already says whose item it is.
But no code ever executed those verdicts: the only disposition
writer was scattered_brain.py's manual `rule` CLI, with no cron and
no caller. 3,538 triaged captures sat "unruled", and the review
gauge (horizon.py: ruled_at IS NULL) reported them to Brian as his
homework, though triage itself had classified only 8 of them as his
(depth brian_decision / brian_review).

This pass is the disposition executor, in the clerk tray loop's
pattern (board/clerk_tray.py):

  1. INVENTORY  every capture at status='triaged' with ruled_at
     NULL (the pile), plus the residue set regardless of age;
  2. MINE       precedent: the capture's own triage verdict and
     depth (rendered under Brian's 2026-11-08 / 2026-11-13 triage
     orders), filing evidence in successbrian_os.wf3_filings,
     exact-duplicate twins, machine-noise clusters (mined live:
     >=20 pile members, >=90% discard-verdicts), existing decider
     packages;
  3. DISPOSE    by class (below). Every disposition stamps
     ruled_at + a ruling_why that begins SYSTEM-DISPOSITION and
     cites its precedent, and writes an append-only audit row to
     atlas.capture_dispositions. A system stamp can never be
     mistaken for Brian's words; nothing is promoted into
     altair.brian_decisions; the provenance standard is untouched;
  4. ESCALATE   only the no-precedent residue — depth
     brian_decision / brian_review — into Brian's inbox
     (successbrian_os.pending_questions, asked_by=
     'clerk-disposition'), each with a system recommendation.
     Residue captures are never dispositioned and keep
     ruled_at NULL: they genuinely await Brian.

Classes, in evaluation order:
  residue-escalated  depth is Brian's -> escalate, never dispose
  dup-park           exact duplicate (title + body hash) of a kept
                     twin -> status 'parked' (recoverable)
  noise-park         machine self-report series -> 'parked'
  verdict-park       discard-candidate verdict -> 'parked'
                     (recoverable; never 'discarded' — sampling
                     proved the REAP discard verdict noisy, and
                     parking is the disposition Brian named)
  kept-filed         wf3-kept with filing evidence -> stamp only
  kept-orphan        wf3-kept, filing owned by the scatter-clerk
                     orphan pass -> stamp only, stamp says so
  stream-owned       stream-filed / owned-work -> stamp only
  park-verdict       park / duplicate verdicts -> 'parked'
  routed-decider     promote-candidate / refine -> decider
                     package ensured (decider_lib, the passup
                     machinery), stamp cites the package id
  routed-pending     same, past the 25/run package-creation rate
                     (passup discipline, oldest first); a later
                     run upgrades the stamp once the package
                     exists
  unclassified       anything else -> left untouched, counted

NOTHING IS EVER DELETED. The only status transition is
triaged -> parked (recoverable, "held, alive"). Brian's
2026-11-27 true-duplicate deletion ruling was scoped to the
filing tray and is NOT widened here: duplicates are parked.

Execution timing (Brian, 2026-12-07 20:56 CST: a daily
runner is "a broom, not automation" — disposition should
happen in the same motion as the verdict): the primary path
is POINT OF VERDICT. verdict_applier.py calls this module's
dispose_captures() in the same cycle it applies a capture's
verdict, so the disposition executes with the verdict, not
hours later. This script's own cron run is the SAFETY NET:
a daily sweep for any triaged capture older than a few
hours that the point-of-verdict path missed (other triage
sources, a failed hook), plus residue escalation and the
routed-pending upgrade sweep.

Age gate: the safety-net sweep dispositions captures
triaged more than 3 hours ago; the point-of-verdict path
has NO age gate (the verdict just landed — that is the
point). Residue escalation has no age gate in either path.

Usage:
    python3 clerk_disposition.py [--dry-run] [--apply]
                                 [--limit N] [--selftest]
--dry-run is the default and writes nothing. --apply writes.
Cron (daily, flock): 05:35 — safety net, after the 04:40
triage, before the 08:45 review pass, so the morning gauge
reads residue-only.
Registered in program_registry as clerk-disposition-pass;
guarded by QA check 'triaged-disposition-fresh'.
"""

import re
import sys
import os
from collections import Counter

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
sys.path.insert(0, "/home/successbrian/successbrian-os/board")

from sbos_common import pg_exec, pg_one, pg_rows  # noqa: E402

DB = "ecosystem_central"
ACTOR = "clerk-disposition"
PACKAGE_RATE = 25  # decider-package creations per run (passup discipline)
AGE_GATE = "3 hours"  # safety-net sweep gate. Was 24h when the
# daily run was the only executor; point-of-verdict execution
# (dispose_captures) has no gate. Brian 2026-12-07 20:56.

DEFAULT_FLIP = ("Brian 2026-12-07 default-flip ruling "
                "(system handles by default; needs-Brian is the "
                "exception)")

AUDIT_DDL = """
create table if not exists atlas.capture_dispositions (
  id serial primary key,
  capture_id integer not null,
  class text not null,
  action text not null,
  precedent text not null,
  ruling_why text,
  actor text not null default 'clerk-disposition',
  created_at timestamptz not null default now()
);
create index if not exists capture_dispositions_cap_idx
  on atlas.capture_dispositions (capture_id);
grant insert, select on atlas.capture_dispositions to successbrian;
grant usage, select on sequence atlas.capture_dispositions_id_seq
  to successbrian;
"""

NOISE_TITLE_RE = re.compile(
    r"(selftest|checks cycle|cycle intel|daily stats)", re.I)


def ensure_audit():
    # The atlas schema is postgres-owned (the clerk_tray family
    # connects as postgres for its tables); DDL runs as postgres,
    # runtime reads/writes use the app role under the grant above.
    pg_exec(AUDIT_DDL, user="postgres", dbname=DB)


def mine_noise_clusters():
    """Clusters whose own triage verdicts are >=90% discard across
    >=20 pile members: machine self-report series, by the numbers
    the pipeline itself rendered."""
    rows = pg_rows(
        "SELECT cluster_key, count(*), "
        "count(*) FILTER (WHERE recommendation = 'discard-candidate') "
        "FROM atlas.scattered_captures "
        "WHERE status = 'triaged' AND ruled_at IS NULL "
        "AND cluster_key IS NOT NULL "
        "GROUP BY cluster_key HAVING count(*) >= 20",
        dbname=DB)
    out = {}
    for key, n, disc in rows:
        if n and disc / n >= 0.9:
            out[key] = (n, disc)
    return out


def fetch_pile():
    rows = pg_rows(
        "SELECT c.id, c.title, c.depth, c.recommendation, "
        "c.cluster_key, coalesce(c.score_reasons, ''), "
        "c.workspace_slug, md5(c.raw_text), "
        "EXISTS (SELECT 1 FROM successbrian_os.wf3_filings f "
        "        WHERE f.capture_id = c.id) "
        "FROM atlas.scattered_captures c "
        "WHERE c.status = 'triaged' AND c.ruled_at IS NULL "
        "AND c.depth NOT IN ('brian_decision', 'brian_review') "
        f"AND c.triaged_at < now() - interval '{AGE_GATE}' "
        "ORDER BY c.id",
        dbname=DB)
    return [dict(id=r[0], title=r[1] or "", depth=r[2],
                 recommendation=r[3], cluster_key=r[4],
                 score_reasons=r[5] or "", workspace_slug=r[6],
                 body_hash=r[7], filed=bool(r[8])) for r in rows]


def fetch_residue():
    rows = pg_rows(
        "SELECT id, title, depth, recommendation, "
        "coalesce(score_reasons, ''), coalesce(context, '') "
        "FROM atlas.scattered_captures "
        "WHERE status = 'triaged' AND ruled_at IS NULL "
        "AND depth IN ('brian_decision', 'brian_review') "
        "ORDER BY id",
        dbname=DB)
    return [dict(id=r[0], title=r[1] or "", depth=r[2],
                 recommendation=r[3], score_reasons=r[4],
                 context=r[5]) for r in rows]


def kept_twins():
    """(title, body_hash) -> lowest capture id, over live rows.
    A pile member whose id is not the twin is an exact duplicate."""
    rows = pg_rows(
        "SELECT title, md5(raw_text), min(id) "
        "FROM atlas.scattered_captures "
        "WHERE status <> 'discarded' "
        "GROUP BY title, md5(raw_text) HAVING count(*) > 1",
        dbname=DB)
    return {(r[0], r[1]): r[2] for r in rows}


def existing_package(cid):
    return pg_one(
        "SELECT id FROM successbrian_os.decider_packages "
        "WHERE source_kind = 'clerk_capture' AND source_ref = %s "
        "ORDER BY id LIMIT 1", (str(cid),), dbname=DB)


def classify(row, twins, noise_clusters):
    """Pure: row + mined context -> (class, ruling_why, precedent).
    The routed class is resolved by the runner (package state);
    residue is handled before this is ever called."""
    if row["depth"] in ("brian_decision", "brian_review"):
        # Defense in depth: residue is NEVER dispositioned, even
        # if a future fetch change lets it reach classify().
        return "residue-skip", None, ""
    rec = row["recommendation"]
    twin = twins.get((row["title"], row["body_hash"]))
    if twin is not None and twin != row["id"]:
        why = ("SYSTEM-DISPOSITION [dup-park] Parked (recoverable, "
               "not deleted): exact duplicate of capture #%d "
               "(same title + body hash). Precedent: duplicate "
               "doctrine, clerk tray loop 2026-11-27 (parked here, "
               "never deleted); %s." % (twin, DEFAULT_FLIP))
        return "dup-park", why, "twin capture #%d" % twin
    ck = row["cluster_key"]
    if (ck in noise_clusters) or NOISE_TITLE_RE.search(row["title"]):
        if ck in noise_clusters:
            n, disc = noise_clusters[ck]
            prec = ("cluster '%s': %d pile members, %d discard "
                    "verdicts (%.0f%%)" % (ck, n, disc,
                                           100.0 * disc / n))
        else:
            prec = "periodic machine-report title pattern"
        why = ("SYSTEM-DISPOSITION [noise-park] Parked "
               "(recoverable): machine self-report series — %s. "
               "Precedent: the series' own triage verdicts; %s."
               % (prec, DEFAULT_FLIP))
        return "noise-park", why, prec
    if rec == "discard-candidate":
        why = ("SYSTEM-DISPOSITION [verdict-park] Parked "
               "(recoverable, held alive — not discarded) on the "
               "standing triage verdict discard-candidate: %s. "
               "Precedent: clerk triage / REAP routing doctrine "
               "(Brian 2026-11-08, 2026-11-13); %s."
               % (row["score_reasons"][:200], DEFAULT_FLIP))
        return "verdict-park", why, "triage verdict discard-candidate"
    if rec == "wf3-kept":
        if row["filed"] or row["workspace_slug"]:
            home = row["workspace_slug"] or "wf3_filings row"
            why = ("SYSTEM-DISPOSITION [kept-filed] WF3-kept "
                   "intel; filed (%s). No ruling required. "
                   "Precedent: clerk WF3 filing; %s."
                   % (home, DEFAULT_FLIP))
            return "kept-filed", why, "wf3 filing: %s" % home
        why = ("SYSTEM-DISPOSITION [kept-orphan] WF3-kept intel; "
               "filing orphan — filing owned by the scatter-clerk "
               "orphan pass, not claimed here. No ruling required. "
               "Precedent: clerk WF3 doctrine; %s." % DEFAULT_FLIP)
        return "kept-orphan", why, "wf3-kept verdict; orphan seam"
    if rec in ("stream-filed", "owned-work"):
        why = ("SYSTEM-DISPOSITION [stream-owned] Triage verdict "
               "%s: already held by its stream/desk. No ruling "
               "required. Precedent: clerk triage doctrine; %s."
               % (rec, DEFAULT_FLIP))
        return "stream-owned", why, "triage verdict %s" % rec
    if rec in ("park", "duplicate"):
        why = ("SYSTEM-DISPOSITION [park-verdict] Parked "
               "(recoverable) on the standing triage verdict "
               "%s: %s. Precedent: clerk triage doctrine; %s."
               % (rec, row["score_reasons"][:200], DEFAULT_FLIP))
        return "park-verdict", why, "triage verdict %s" % rec
    if rec in ("promote-candidate", "refine"):
        return "routed", None, "passup lane (Brian 2026-11-08)"
    return "unclassified", None, ""


def stamp(cid, why, park=False):
    if park:
        return pg_exec(
            "UPDATE atlas.scattered_captures SET status = 'parked', "
            "ruled_at = now(), ruling_why = %s "
            "WHERE id = %s AND ruled_at IS NULL "
            "AND status = 'triaged'", (why, cid), dbname=DB)
    return pg_exec(
        "UPDATE atlas.scattered_captures SET ruled_at = now(), "
        "ruling_why = %s WHERE id = %s AND ruled_at IS NULL "
        "AND status = 'triaged'", (why, cid), dbname=DB)


def audit(cid, cls, action, precedent, why):
    pg_exec(
        "INSERT INTO atlas.capture_dispositions "
        "(capture_id, class, action, precedent, ruling_why, actor) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (cid, cls, action, precedent, why, ACTOR), dbname=DB)


def escalate(row, apply):
    marker = "capture-disposition:capture-%d" % row["id"]
    seen = pg_one(
        "SELECT count(*) FROM successbrian_os.pending_questions "
        "WHERE status = 'open' AND context LIKE %s",
        ("%" + marker + "%",), dbname=DB)
    if seen:
        return "already-queued"
    if not apply:
        return "would-escalate"
    rec = ("System recommendation: triage rendered '%s' "
           "(score_reasons: %s). Depth class '%s' — no precedent "
           "on record; this one is genuinely Brian's to rule."
           % (row["recommendation"], row["score_reasons"][:300],
              row["depth"]))
    pg_exec(
        "INSERT INTO successbrian_os.pending_questions "
        "(asked_by, question, context, research_notes, priority) "
        "VALUES (%s, %s, %s, %s, 2)",
        (ACTOR,
         "Capture #%d needs your ruling: %s" % (row["id"],
                                                row["title"][:300]),
         "%s\ncapture_id=%d depth=%s\n%s"
         % (marker, row["id"], row["depth"], row["context"][:2000]),
         rec),
        dbname=DB)
    audit(row["id"], "residue-escalated", "escalated",
          "depth=%s (no precedent)" % row["depth"], None)
    return "escalated"


def upgrade_pending(apply):
    """routed-pending stamps whose package now exists get the
    routed-decider stamp; audit is append-only, history kept."""
    rows = pg_rows(
        "SELECT DISTINCT ON (d.capture_id) d.capture_id "
        "FROM atlas.capture_dispositions d "
        "JOIN atlas.scattered_captures c ON c.id = d.capture_id "
        "WHERE d.class = 'routed-pending' "
        "AND c.ruling_why LIKE 'SYSTEM-DISPOSITION [routed-pending]%' "
        "ORDER BY d.capture_id", dbname=DB)
    done = 0
    for (cid,) in rows:
        pid = existing_package(cid)
        if not pid:
            continue
        why = ("SYSTEM-DISPOSITION [routed-decider] Reasoning-"
               "grade; decider package #%d (created by the "
               "passup lane after the routed-pending stamp). "
               "Precedent: Brian 2026-11-08 passup lane; %s."
               % (pid, DEFAULT_FLIP))
        if apply:
            n = pg_exec(
                "UPDATE atlas.scattered_captures SET ruling_why = %s "
                "WHERE id = %s AND ruling_why LIKE "
                "'SYSTEM-DISPOSITION [routed-pending]%'",
                (why, cid), dbname=DB)
            if n:
                audit(cid, "routed-decider", "stamp-upgraded",
                      "decider package #%d" % pid, why)
                done += 1
        else:
            done += 1
    return done


def run(apply=False, limit=None):
    ensure_audit()
    counts = Counter()
    examples = {}

    def note(cls, cid):
        counts[cls] += 1
        examples.setdefault(cls, cid)

    upgraded = upgrade_pending(apply)
    if upgraded:
        counts["routed-upgraded"] = upgraded

    # Residue first: escalate, never dispose.
    for row in fetch_residue():
        note("residue-" + escalate(row, apply), row["id"])

    twins = kept_twins()
    noise = mine_noise_clusters()
    state = {"created": 0}
    for row in fetch_pile():
        if limit and sum(counts.values()) >= limit:
            break
        note(_dispose_one(row, twins, noise, apply, state),
             row["id"])
    return counts, examples


def _dispose_one(row, twins, noise, apply, state):
    """Classify and (when apply) execute one capture's
    disposition: stamp (+ audit), parking where the class
    parks. state carries the per-call package-creation
    counter (PACKAGE_RATE discipline, shared across the
    call). Returns the final class. Residue never reaches
    here as a disposition — classify() hard-refuses it
    (defense in depth) and callers route it to escalate()."""
    import decider_lib
    cls, why, prec = classify(row, twins, noise)
    if cls in ("unclassified", "residue-skip"):
        return cls
    if cls == "routed":
        pid = existing_package(row["id"])
        if pid:
            cls = "routed-decider"
            why = ("SYSTEM-DISPOSITION [routed-decider] "
                   "Reasoning-grade; decider package #%d. "
                   "Precedent: Brian 2026-11-08 passup lane; "
                   "%s." % (pid, DEFAULT_FLIP))
            prec = "decider package #%d" % pid
        elif state["created"] < PACKAGE_RATE:
            state["created"] += 1
            if apply:
                body = pg_one(
                    "SELECT coalesce(context, '') || '\n\n' || "
                    "coalesce(raw_text, '') FROM "
                    "atlas.scattered_captures WHERE id = %s",
                    (row["id"],), dbname=DB) or ""
                pid = decider_lib.create_package(
                    "clerk_capture", str(row["id"]), row["title"],
                    body[:8000])
            cls = "routed-decider"
            why = ("SYSTEM-DISPOSITION [routed-decider] "
                   "Reasoning-grade; decider package created "
                   "by this pass (passup machinery). Precedent: "
                   "Brian 2026-11-08 passup lane; %s."
                   % DEFAULT_FLIP)
            prec = "decider package (created this run)"
        else:
            cls = "routed-pending"
            why = ("SYSTEM-DISPOSITION [routed-pending] "
                   "Reasoning-grade; routed to the decider "
                   "lane, package queued behind the %d/run "
                   "creation rate (passup discipline, oldest "
                   "first). Precedent: Brian 2026-11-08 "
                   "passup lane; %s." % (PACKAGE_RATE,
                                         DEFAULT_FLIP))
            prec = "passup lane; rate-limited"
    park = cls in ("dup-park", "noise-park", "verdict-park",
                   "park-verdict")
    if apply:
        n = stamp(row["id"], why, park=park)
        if not n:
            return "raced-skip"
        audit(row["id"], cls, "parked" if park else "stamped",
              prec, why)
    return cls


def fetch_by_ids(ids):
    rows = pg_rows(
        "SELECT c.id, c.title, c.depth, c.recommendation, "
        "c.cluster_key, coalesce(c.score_reasons, ''), "
        "c.workspace_slug, md5(c.raw_text), "
        "coalesce(c.context, ''), "
        "EXISTS (SELECT 1 FROM successbrian_os.wf3_filings f "
        "        WHERE f.capture_id = c.id) "
        "FROM atlas.scattered_captures c "
        "WHERE c.id = ANY(%s) AND c.status = 'triaged' "
        "AND c.ruled_at IS NULL "
        "ORDER BY c.id",
        (list(ids),), dbname=DB)
    return [dict(id=r[0], title=r[1] or "", depth=r[2],
                 recommendation=r[3], cluster_key=r[4],
                 score_reasons=r[5] or "", workspace_slug=r[6],
                 body_hash=r[7], context=r[8],
                 filed=bool(r[9])) for r in rows]


def dispose_captures(ids, apply=True):
    """Point-of-verdict disposition (Brian, 2026-12-07 20:56
    CST): execute the disposition for specific captures in
    the same cycle their verdict landed. Called by
    verdict_applier right after it applies a verdict — the
    disposition is part of the verdict's motion, not a later
    sweep. NO age gate. Residue (depth brian_decision /
    brian_review) is escalated to Brian's inbox, never
    dispositioned — and classify() hard-refuses it besides.
    Returns a Counter of outcome classes."""
    ensure_audit()
    counts = Counter()
    if not ids:
        return counts
    twins = kept_twins()
    noise = mine_noise_clusters()
    state = {"created": 0}
    for row in fetch_by_ids(ids):
        if row["depth"] in ("brian_decision", "brian_review"):
            counts["residue-" + escalate(row, apply)] += 1
            continue
        counts[_dispose_one(row, twins, noise, apply,
                            state)] += 1
    return counts


def pile_count():
    return pg_one(
        "SELECT count(*) FROM atlas.scattered_captures "
        "WHERE status = 'triaged' AND ruled_at IS NULL", dbname=DB)


def selftest():
    failures = []

    def row(**kw):
        base = dict(id=1, title="t", depth="team_working",
                    recommendation=None, cluster_key=None,
                    score_reasons="sr", workspace_slug=None,
                    body_hash="h", filed=False)
        base.update(kw)
        return base

    cls, _, _ = classify(row(recommendation="discard-candidate"),
                         {}, {})
    if cls != "verdict-park":
        failures.append("discard-candidate -> %s" % cls)
    cls, _, _ = classify(row(recommendation="wf3-kept", filed=True),
                         {}, {})
    if cls != "kept-filed":
        failures.append("wf3 filed -> %s" % cls)
    cls, _, _ = classify(row(recommendation="wf3-kept"), {}, {})
    if cls != "kept-orphan":
        failures.append("wf3 orphan -> %s" % cls)
    cls, _, _ = classify(row(recommendation="promote-candidate"),
                         {}, {})
    if cls != "routed":
        failures.append("promote -> %s" % cls)
    cls, _, _ = classify(row(title="dup", body_hash="hh"),
                         {("dup", "hh"): 7}, {})
    if cls != "dup-park":
        failures.append("dup -> %s" % cls)
    cls, _, _ = classify(row(cluster_key="noise-x",
                             recommendation="discard-candidate"),
                         {}, {"noise-x": (30, 29)})
    if cls != "noise-park":
        failures.append("noise -> %s" % cls)
    cls, _, _ = classify(row(recommendation="stream-filed"), {}, {})
    if cls != "stream-owned":
        failures.append("stream -> %s" % cls)
    cls, _, _ = classify(row(recommendation=None), {}, {})
    if cls != "unclassified":
        failures.append("none -> %s" % cls)
    cls, _, _ = classify(row(depth="brian_decision",
                             recommendation="wf3-kept"), {}, {})
    if cls != "residue-skip":
        failures.append("residue depth -> %s (must refuse)" % cls)
    cls, _, _ = classify(row(depth="brian_review",
                             recommendation="discard-candidate"),
                         {}, {})
    if cls != "residue-skip":
        failures.append("residue review -> %s (must refuse)"
                        % cls)
    if dispose_captures([]) != Counter():
        failures.append("dispose_captures([]) not empty")
    # Audit DDL + rolled-back write probe (no rows left behind).
    ensure_audit()
    import psycopg2
    conn = psycopg2.connect(dbname=DB, host="localhost",
                            user="postgres")
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO atlas.capture_dispositions (capture_id, class, "
        "action, precedent, actor) VALUES (-1, 'selftest', "
        "'probe', 'selftest', 'clerk-disposition')")
    conn.rollback()
    cur.execute("SELECT count(*) FROM atlas.capture_dispositions "
                "WHERE capture_id = -1")
    if cur.fetchone()[0] != 0:
        failures.append("rollback probe left a row")
    conn.close()
    if failures:
        print("SELFTEST FAILED: %s" % "; ".join(failures))
        return 1
    print("CLERK_DISPOSITION_SELFTEST_OK")
    return 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    apply = "--apply" in args
    limit = None
    if "--limit" in args:
        limit = int(args[args.index("--limit") + 1])
    before = pile_count()
    counts, examples = run(apply=apply, limit=limit)
    mode = "APPLY" if apply else "DRY-RUN"
    print("clerk_disposition %s: pile before=%d" % (mode, before))
    for cls in sorted(counts):
        print("  %-22s %5d   (first: capture #%s)"
              % (cls, counts[cls], examples.get(cls)))
    if apply:
        print("  pile after=%d" % pile_count())
    return 0


if __name__ == "__main__":
    sys.exit(main())
