#!/usr/bin/env python3
"""restriction_audit — Restriction Guard, deterministic layer (B55 piece 1).

Spec: tools/restriction_audit/RESTRICTION_AUDIT_SPEC.md (Brian 2026-11-28:
"Build it, but reports monthly" 11:12, superseded 11:19 "I want weekly
reviews, not monthly" — weekly cadence governs).

This piece is the cheap deterministic layer only:
  extract   restriction clauses from operative text (AGENTS.md / MEMORY.md /
            cron-body files passed with --path), each pre-classed by
            provenance: A-quoted (Brian's quoted words on the line),
            B-labeled (ASSISTANT DEFAULT (provisional)), or
            C-no-quote-candidate (unlabeled — a defect candidate per spec
            4a, NOT a final judgment).
  census    counts by pre-class + deferral-marker counts in run logs
            ("no fix attempt", "not a cycle fix", "flagged for Brian").
  ratify    weekly grouped ratification list ->
            tools/restriction_audit/ratification/ratification-YYYY-MM-DD.md
            + LATEST.md pointer (his words vs enforced text per item).
  sweep     extract + census + ratify, and reports the census to
            Lyra's table (clerk_checkins) so her heartbeat sees the
            weekly sweep land (--no-lyra opts out; best-effort, a
            failed report never fails the sweep). --file-captures
            files ONE Intel
            Bridge capture per NEW C-no-quote candidate (idempotent state
            file, --capture-limit caps a run; default files none).

Final A/B/C/R classification (B-widened / B-unquoted / R-reverse) is the
Einstein-or-better judgment pass (spec A5). Piece 6 wires its queue:
  classify-queue    build one judgment packet per A-quoted / C candidate
                    clause not yet dispatched or classified (dry-run
                    listing by default; --dispatch --limit N sends that
                    many to Einstein via the REAP bus, priority 3,
                    idempotent by clause id).
  classify-collect  land dispatched verdicts from the outbox into
                    state/classify_results.jsonl, parsing the exact
                    CLASS line; an unparsable reply lands as ERROR,
                    recorded, never silently retried.
  classify-status   machinery guard: clause census + queue counts.
  classify-file     file ONE Intel Bridge capture per landed flag
                    verdict (B-widened / B-unquoted / C-no-quote /
                    R-reverse; A-supported and ERROR never file),
                    idempotent by clause id, dry-run by default
                    (--go --limit N writes, capped).
The audit NEVER edits or deletes operative text: flags are
reported, corrections are Brian's.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE_DIR = HERE / "restriction_audit" / "state"
RATIFY_DIR = HERE / "restriction_audit" / "ratification"

RESTRICTION_RE = re.compile(
    r"\b(never|do not|must not|must never|shall not|not allowed|"
    r"prohibited|read-only|flag(?:ged)? for Brian|only when|"
    r"must not)\b", re.I)
QUOTE_RE = re.compile(r'"([^"]{2,600})"|“([^”]{2,600})”|«([^»]{2,600})»')
BRIAN_RE = re.compile(r"\bBrian\b")
ASSISTANT_DEFAULT = "ASSISTANT DEFAULT (provisional)"
DEFERRAL_MARKERS = ("no fix attempt", "not a cycle fix", "flagged for Brian",
                    "needs Brian to decide", "parked for Brian")


def quotes_of(text):
    out = []
    for m in QUOTE_RE.finditer(text):
        q = next((g for g in m.groups() if g), "").strip()
        if q:
            out.append(q)
    return out


def pre_class(line):
    if ASSISTANT_DEFAULT in line:
        return "B-labeled"
    if BRIAN_RE.search(line) and quotes_of(line):
        return "A-quoted"
    return "C-no-quote-candidate"


def clause_id(source, line_no, text):
    h = hashlib.sha1(f"{source}:{line_no}:{text}".encode()).hexdigest()[:12]
    return f"ra-{h}"


def extract(paths):
    rows = []
    for p in paths:
        path = Path(p).expanduser()
        if not path.is_file():
            print(f"skip missing: {path}", file=sys.stderr)
            continue
        for ln, line in enumerate(
                path.read_text(errors="replace").splitlines(), 1):
            s = line.strip()
            if len(s) < 25 or not RESTRICTION_RE.search(s):
                continue
            rows.append({
                "id": clause_id(str(path), ln, s),
                "source": str(path), "line": ln,
                "text": s[:600], "quotes": quotes_of(s)[:4],
                "pre_class": pre_class(s),
            })
    return rows


def deferral_counts(paths):
    counts = {m: 0 for m in DEFERRAL_MARKERS}
    for p in paths:
        path = Path(p).expanduser()
        if not path.is_file():
            continue
        text = path.read_text(errors="replace").lower()
        for m in DEFERRAL_MARKERS:
            counts[m] += text.count(m.lower())
    return counts


def census(rows, deferrals):
    by = {}
    for r in rows:
        by[r["pre_class"]] = by.get(r["pre_class"], 0) + 1
    return {"total_clauses": len(rows), "by_pre_class": by,
            "deferral_markers": deferrals,
            "generated": date.today().isoformat()}


FINAL_FLAG_CLASSES = ("B-widened", "B-unquoted", "C-no-quote",
                      "R-reverse")


def final_classes():
    """{clause_id: final class} from landed Einstein verdicts (B55
    piece 55). ERROR verdicts are not final classes and never count."""
    out = {}
    f = STATE_DIR / "classify_results.jsonl"
    if f.is_file():
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("class") and rec["class"] != "ERROR":
                out[rec["id"]] = rec["class"]
    return out


def ratification_md(rows, cen, limit=40, final=None):
    cands = [r for r in rows if r["pre_class"] == "C-no-quote-candidate"]
    final = final or {}
    matched = {r["id"]: final[r["id"]] for r in rows if r["id"] in final}
    by_final = {}
    for cls in matched.values():
        by_final[cls] = by_final.get(cls, 0) + 1
    unclassified = len(rows) - len(matched)
    if matched:
        intro = ("Weekly list (Brian 2026-11-28 11:19). Final classes "
                 "are the Einstein-or-better judgment pass; flagged "
                 "classes are listed in full below. Keep/strike is "
                 "Brian's — this file edits nothing.")
    else:
        intro = ("Weekly list (Brian 2026-11-28 11:19). Deterministic "
                 "pre-classes only; final A/B/C/R judgment is the "
                 "Einstein-or-better pass. Keep/strike is Brian's — "
                 "this file edits nothing.")
    lines = [
        f"# Restriction ratification list — {cen['generated']}",
        "",
        intro,
        "",
        f"Clauses: {cen['total_clauses']}  by pre-class: "
        + ", ".join(f"{k}={v}" for k, v in sorted(cen['by_pre_class'].items())),
    ]
    if matched:
        lines.append(
            f"Final classes ({len(matched)} of {len(rows)} classified, "
            f"{unclassified} unclassified): "
            + ", ".join(f"{k}={v}" for k, v in sorted(by_final.items())))
    lines += [
        "Deferral markers: "
        + ", ".join(f"{k}={v}" for k, v in cen['deferral_markers'].items()),
        "",
    ]
    if matched:
        for cls in FINAL_FLAG_CLASSES:
            flagged = [r for r in rows if matched.get(r["id"]) == cls]
            if not flagged:
                continue
            lines += [f"## {cls} (all {len(flagged)})", ""]
            for r in flagged:
                words = ("; ".join(r["quotes"]) if r["quotes"]
                         else "(none quoted on the line)")
                lines += [f"- `{r['id']}` {r['source']}:{r['line']}",
                          f"  enforced text: {r['text'][:300]}",
                          f"  Brian's words: {words[:300]}", ""]
        return "\n".join(lines) + "\n"
    lines += [
        f"## C-no-quote candidates (showing {min(limit, len(cands))} "
        f"of {len(cands)})",
        "",
    ]
    for r in cands[:limit]:
        lines += [f"- `{r['id']}` {r['source']}:{r['line']}",
                  f"  enforced text: {r['text'][:300]}",
                  "  Brian's words: (none quoted on the line)", ""]
    return "\n".join(lines) + "\n"


def file_captures(rows, limit):
    """One capture per NEW C candidate, idempotent, capped. Opt-in only."""
    import subprocess
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    sp = STATE_DIR / "capture_state.json"
    state = json.loads(sp.read_text()) if sp.exists() else {"filed": []}
    tool = HERE / "atlas" / "atlas_manage.py"
    filed = skipped = 0
    for r in rows:
        if filed >= limit:
            break
        if r["pre_class"] != "C-no-quote-candidate":
            continue
        if r["id"] in state["filed"]:
            skipped += 1
            continue
        raw = (f"RESTRICTION-AUDIT FLAG [{r['id']}] {r['source']}:"
               f"{r['line']}\nENFORCED TEXT: {r['text'][:500]}\n"
               "No Brian quote and no ASSISTANT DEFAULT label on the "
               "line (spec 4a defect candidate; final class needs the "
               "Einstein-or-better pass). Flag only — do not edit "
               "without Brian's word.")
        res = subprocess.run(
            [sys.executable, str(tool), "capture", "--actor",
             "restriction-audit", "--title",
             f"Restriction-audit flag: {r['text'][:70]}",
             "--context", "restriction_audit.py weekly sweep (B55)",
             "--raw", raw], capture_output=True, text=True, timeout=120)
        if res.returncode == 0:
            state["filed"].append(r["id"])
            filed += 1
        else:
            print(f"capture failed {r['id']}: {res.stderr[:160]}",
                  file=sys.stderr)
    sp.write_text(json.dumps(state, indent=1))
    return filed, skipped


CORPUS_SKIP_DIRS = {"_archive", "_invalid", "runonce"}


def corpus_paths(corpus_dir):
    """Operative-text files under a collector corpus dir (B55 piece 2):
    every *.md recursively, skipping archived/invalid/one-shot bodies --
    dead text is not operative and must not flag."""
    root = Path(corpus_dir).expanduser()
    if not root.is_dir():
        print(f"skip missing corpus dir: {root}", file=sys.stderr)
        return []
    return [str(f) for f in sorted(root.rglob("*.md"))
            if not (set(f.relative_to(root).parts[:-1]) & CORPUS_SKIP_DIRS)]


MANIFEST_NAME = ".corpus-manifest.json"
REQUIRED_CORPUS = ("AGENTS.md", "MEMORY.md")


def corpus_status(corpus_dir, max_age_days=8, now=None):
    """B55 piece 3: is the collector corpus fresh and untampered?

    The corpus is pushed from the Muse workspace (AGENTS/MEMORY/cron.d)
    by restriction_corpus_push.py, which stamps MANIFEST_NAME with the
    push time and a sha256 per file. Status is FRESH only when the
    manifest exists, is younger than max_age_days, the required files
    are present, and every manifest hash still matches the file on
    disk (drift = someone edited the copy, or a partial push)."""
    root = Path(corpus_dir).expanduser()
    now = now or datetime.now(timezone.utc)
    out = {"corpus_dir": str(root), "max_age_days": max_age_days,
           "files": 0, "pushed_at": None, "age_days": None,
           "missing": [], "drift": [], "status": None}
    mp = root / MANIFEST_NAME
    if not mp.is_file():
        out["status"] = "CORPUS_MISSING_MANIFEST"
        return out
    try:
        man = json.loads(mp.read_text())
        pushed = datetime.fromisoformat(man["pushed_at"])
        if pushed.tzinfo is None:
            pushed = pushed.replace(tzinfo=timezone.utc)
    except Exception as e:
        out["status"] = "CORPUS_BAD_MANIFEST"
        out["error"] = str(e)[:200]
        return out
    out["pushed_at"] = man["pushed_at"]
    out["age_days"] = round((now - pushed).total_seconds() / 86400, 2)
    entries = man.get("files") or {}
    out["files"] = len(entries)
    for req in REQUIRED_CORPUS:
        if req not in entries or not (root / req).is_file():
            out["missing"].append(req)
    for rel, sha in sorted(entries.items()):
        f = root / rel
        if not f.is_file():
            if rel not in out["missing"]:
                out["missing"].append(rel)
        elif hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            out["drift"].append(rel)
    if out["missing"]:
        out["status"] = "CORPUS_MISSING_FILES"
    elif out["drift"]:
        out["status"] = "CORPUS_DRIFT"
    elif out["age_days"] > max_age_days:
        out["status"] = "CORPUS_STALE"
    else:
        out["status"] = "CORPUS_FRESH"
    return out


def default_paths():
    home = Path.home()
    return [str(home / "AGENTS.md"), str(home / "MEMORY.md"),
            str(HERE.parent / "AGENTS.md")]



def lyra_report(cen):
    """(title, body) for Lyra's table: the sweep census in one row,
    so absence of the weekly row is itself visible to her heartbeat."""
    by = cen.get("by_pre_class", {})
    title = (f"restriction-audit sweep {cen.get('generated', '?')}: "
             f"{cen.get('total_clauses', 0)} clauses "
             f"(A-quoted={by.get('A-quoted', 0)}, "
             f"B-labeled={by.get('B-labeled', 0)}, "
             f"C-no-quote-candidate={by.get('C-no-quote-candidate', 0)})")
    fin = cen.get("final_classes") or {}
    if fin:
        body = ("ratification list: tools/restriction_audit/ratification/"
                "LATEST.md; final classes " +
                ", ".join(f"{k}={v}" for k, v in sorted(fin.items())) +
                f"; unclassified={cen.get('unclassified', 0)}")
    else:
        body = ("ratification list: tools/restriction_audit/ratification/"
                "LATEST.md; final A/B/C/R classification still owed "
                "(Einstein-or-better pass)")
    return title, body


def report_to_lyra(cen, writer=None):
    """Best-effort clerk_checkins write; returns True/False, never raises."""
    title, body = lyra_report(cen)
    try:
        if writer is None:
            sys.path.insert(0, str(HERE))
            import sbos_common as sc
            writer = sc.lyra_write
        return bool(writer("restriction-audit", "sweep", title, body,
                           cen, "B55", 100))
    except Exception as e:  # visibility must not break the sweep
        print(f"!! lyra report failed: {e}", file=sys.stderr)
        return False



def lyra_status(max_age_days=9, rows=None):
    """Is the latest sweep row in Lyra's table fresh (weekly + slack)?"""
    if rows is None:
        sys.path.insert(0, str(HERE))
        import sbos_common as sc
        rows = sc.lyra_recent(1, "restriction-audit")
    if not rows:
        return {"status": "LYRA_MISSING", "rows": 0}
    created = rows[0].get("created_at")
    if isinstance(created, str):
        created = datetime.fromisoformat(created)
    age = (datetime.now(timezone.utc)
           - created.astimezone(timezone.utc)).total_seconds() / 86400
    return {"status": "LYRA_FRESH" if age <= max_age_days else "LYRA_STALE",
            "age_days": round(age, 2), "max_age_days": max_age_days,
            "latest_id": rows[0].get("id")}


def run_sweep(paths, log_paths, do_captures, capture_limit,
              lyra=True):
    rows = extract(paths)
    cen = census(rows, deferral_counts(log_paths))
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    RATIFY_DIR.mkdir(parents=True, exist_ok=True)
    (STATE_DIR / "census.json").write_text(json.dumps(cen, indent=1))
    (STATE_DIR / "clauses.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows) + ("\n" if rows else ""))
    final = final_classes()
    cen["final_classes"] = {}
    for r in rows:
        if r["id"] in final:
            cls = final[r["id"]]
            cen["final_classes"][cls] = cen["final_classes"].get(cls, 0) + 1
    cen["unclassified"] = len(rows) - sum(cen["final_classes"].values())
    md = ratification_md(rows, cen, final=final)
    (STATE_DIR / "census.json").write_text(json.dumps(cen, indent=1))
    dated = RATIFY_DIR / f"ratification-{cen['generated']}.md"
    dated.write_text(md)
    (RATIFY_DIR / "LATEST.md").write_text(md)
    out = {"census": cen, "ratification": str(dated),
           "latest": str(RATIFY_DIR / "LATEST.md")}
    if do_captures:
        filed, skipped = file_captures(rows, capture_limit)
        out["captures_filed"] = filed
        out["captures_skipped"] = skipped
    if lyra:
        out["lyra_reported"] = report_to_lyra(cen)
    print(json.dumps(out, indent=1))
    ok = cen["total_clauses"] > 0 and dated.is_file()
    print("RESTRICTION_AUDIT_OK" if ok else "RESTRICTION_AUDIT_EMPTY")
    return 0 if ok else 1



CLASSIFY_CLASSES = ("A-supported", "B-widened", "B-unquoted",
                    "C-no-quote", "R-reverse")
CLASSIFY_RE = re.compile(
    r"^CLASS:\s*(" + "|".join(CLASSIFY_CLASSES) + r")\s*$", re.M)


def parse_class(text):
    """Strict CLASS-line parse; anything else is None (an ERROR landing,
    never a guessed class)."""
    m = CLASSIFY_RE.search(text or "")
    return m.group(1) if m else None


def classify_candidates(rows, done_ids, dispatched_ids):
    """Clauses owing Einstein judgment: A-quoted (does the quote carry
    the restriction at this scope, or was it widened?) and C candidates
    (no Brian quote on the line). B-labeled already carries its label.
    Idempotent: dispatched or classified ids never re-queue."""
    return [r for r in rows
            if r["pre_class"] in ("A-quoted", "C-no-quote-candidate")
            and r["id"] not in done_ids
            and r["id"] not in dispatched_ids]


def build_classify_prompt(row):
    quotes = "\n".join(f'  - "{q}"' for q in row.get("quotes") or []) \
        or "  (none quoted on the line)"
    return (
        "You are Einstein judging one restriction clause from Brian's "
        "operative instructions (Restriction Guard, spec A5). Decide "
        "whether Brian's own quoted words, read plainly, carry this "
        "restriction at the scope the line enforces.\n\n"
        f"ENFORCED TEXT ({row['source']}:{row['line']}):\n"
        f"{row['text'][:600]}\n\n"
        f"QUOTED WORDS ON THE LINE:\n{quotes}\n\n"
        "Classes:\n"
        "- A-supported: a Brian quote on the line carries the "
        "restriction at this scope.\n"
        "- B-widened: a Brian quote exists but the line enforces more "
        "than the quote says (wider scope, stronger verb, added "
        "condition).\n"
        "- B-unquoted: no Brian quote carries it; it reads as an "
        "assistant default, but nothing on the line contradicts a "
        "Brian ruling.\n"
        "- C-no-quote: no Brian quote and no assistant-default label; "
        "provenance defect candidate.\n"
        "- R-reverse: the line contradicts or re-opens a settled "
        "Brian ruling quoted on the line.\n\n"
        "Answer in exactly two lines, nothing else:\n"
        "CLASS: <one class from the list above>\n"
        "EVIDENCE: <one sentence naming the words that decide it>")


def load_jsonl(path):
    path = Path(path)
    if not path.is_file():
        return []
    return [json.loads(l) for l in path.read_text().splitlines()
            if l.strip()]


def classify_queue(limit=5, dispatch=False, dispatcher=None):
    """B55 piece 6: queue Einstein judgment packets for unclassified
    clauses. Dry-run by default (packets file + counts only);
    --dispatch sends up to limit via REAP and records bus ids so a
    clause is never dispatched twice."""
    rows = load_jsonl(STATE_DIR / "clauses.jsonl")
    done = {r["id"] for r in load_jsonl(
        STATE_DIR / "classify_results.jsonl")}
    dispatched = {r["id"] for r in load_jsonl(
        STATE_DIR / "classify_dispatched.jsonl")}
    cands = classify_candidates(rows, done, dispatched)
    batch = cands[:max(0, limit)]
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    packets = [{"id": r["id"], "pre_class": r["pre_class"],
                "probe_id": f"restriction-classify-{r['id']}",
                "prompt": build_classify_prompt(r)} for r in batch]
    (STATE_DIR / "classify_packets.jsonl").write_text(
        "".join(json.dumps(pk) + "\n" for pk in packets))
    sent = 0
    if dispatch and batch:
        if dispatcher is None:
            sys.path.insert(0, str(HERE))
            import sbos_common as sc

            def dispatcher(pk):
                packet = sc.build_reap_packet(
                    pk["prompt"], source="restriction-audit",
                    probe_id=pk["probe_id"], section="classify",
                    item_ref=pk["id"], max_tokens=300)
                return sc.dispatch_reap_packet(
                    packet, source="restriction-audit", priority=3)
        with (STATE_DIR / "classify_dispatched.jsonl").open("a") as f:
            for pk in packets:
                eid = dispatcher(pk)
                f.write(json.dumps(
                    {"id": pk["id"], "bus_event": eid,
                     "probe_id": pk["probe_id"],
                     "at": datetime.now(timezone.utc).isoformat()})
                    + "\n")
                f.flush()
                sent += 1
    print(json.dumps({"clauses": len(rows), "classified": len(done),
                      "dispatched_total": len(dispatched) + sent,
                      "candidates": len(cands), "batch": len(batch),
                      "sent": sent,
                      "remaining_after_batch": len(cands) - sent},
                     indent=1))
    ok = len(rows) > 0
    print("RESTRICTION_CLASSIFY_QUEUE_OK" if ok
          else "RESTRICTION_CLASSIFY_QUEUE_EMPTY")
    return 0 if ok else 1


def classify_collect():
    """Land dispatched Einstein verdicts from the outbox (the
    ruling_audit collect shape). Unparsable or failed events land as
    ERROR records so the dead way is on record."""
    dispatched = {r["id"]: r["bus_event"] for r in load_jsonl(
        STATE_DIR / "classify_dispatched.jsonl")}
    done = {r["id"] for r in load_jsonl(
        STATE_DIR / "classify_results.jsonl")}
    todo = {cid: eid for cid, eid in dispatched.items()
            if cid not in done}
    new = running = 0
    if todo:
        sys.path.insert(0, str(HERE))
        import sbos_common as sc
        eids = list(todo.values())
        ev = {r[0]: {"status": r[1], "last_error": r[2]}
              for r in sc.pg_rows(
                  "SELECT id, status, last_error FROM bus.events "
                  "WHERE id = ANY(%s)", (eids,))}
        results = {}
        for r in sc.pg_rows(
                "SELECT body FROM successbrian_os.outbox "
                "WHERE message_type='inference_result' "
                "AND (body::jsonb->>'event_id')::bigint = ANY(%s)",
                (eids,)):
            b = json.loads(r[0])
            results[int(b["event_id"])] = b
        with (STATE_DIR / "classify_results.jsonl").open("a") as f:
            for cid, eid in todo.items():
                e = ev.get(eid)
                if e is None:
                    continue
                if e["status"] in ("pending", "processing"):
                    running += 1
                    continue
                if e["status"] == "done" and eid in results:
                    res = results[eid].get("result") or {}
                    text = (res.get("text") or "").strip()
                    rec = {"id": cid,
                           "class": parse_class(text) or "ERROR",
                           "model": res.get("engine") or "reap",
                           "raw": text[:400], "secs": res.get("wall_s")}
                else:
                    rec = {"id": cid, "class": "ERROR", "model": "reap",
                           "raw": (e.get("last_error") or
                                   f"event ended {e['status']} with "
                                   "no result")[:400], "secs": None}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                new += 1
    landed = load_jsonl(STATE_DIR / "classify_results.jsonl")
    by = {}
    for r in landed:
        by[r["class"]] = by.get(r["class"], 0) + 1
    print(json.dumps({"dispatched": len(dispatched),
                      "landed": len(landed), "new": new,
                      "running": running, "by_class": by}, indent=1))
    print("RESTRICTION_CLASSIFY_COLLECT_OK")
    return 0


def classify_status():
    rows = load_jsonl(STATE_DIR / "clauses.jsonl")
    dispatched = load_jsonl(STATE_DIR / "classify_dispatched.jsonl")
    landed = load_jsonl(STATE_DIR / "classify_results.jsonl")
    cands = classify_candidates(
        rows, {r["id"] for r in landed},
        {r["id"] for r in dispatched})
    by = {}
    for r in landed:
        by[r["class"]] = by.get(r["class"], 0) + 1
    print(json.dumps({"clauses": len(rows),
                      "dispatched": len(dispatched),
                      "landed": len(landed), "by_class": by,
                      "candidates_remaining": len(cands)}, indent=1))
    ok = len(rows) > 0
    print("RESTRICTION_CLASSIFY_OK" if ok
          else "RESTRICTION_CLASSIFY_EMPTY")
    return 0 if ok else 1


FLAG_CLASSES = ("B-widened", "B-unquoted", "C-no-quote", "R-reverse")


def classify_flag_rows(clauses, landed, filed_ids):
    """Landed verdicts that owe a capture: flag classes only, not yet
    filed. A-supported is the guard working; ERROR is a dead way on
    record, not a flag against operative text."""
    by_id = {r["id"]: r for r in clauses}
    out = []
    for rec in landed:
        if rec.get("class") in FLAG_CLASSES \
                and rec["id"] not in filed_ids \
                and rec["id"] in by_id:
            out.append((by_id[rec["id"]], rec))
    return out


def classify_file(limit=5, go=False, filer=None):
    """B55 piece 7: capture filing after classification filtering.
    Dry-run lists what would file; --go files up to limit captures
    (atlas_manage capture, the file_captures route) and records ids
    so a clause never files twice."""
    clauses = load_jsonl(STATE_DIR / "clauses.jsonl")
    landed = load_jsonl(STATE_DIR / "classify_results.jsonl")
    sp = STATE_DIR / "classify_capture_state.json"
    state = json.loads(sp.read_text()) if sp.exists() else {"filed": []}
    flags = classify_flag_rows(clauses, landed, set(state["filed"]))
    batch = flags[:max(0, limit)]
    filed = []
    errors = []
    if go and batch:
        if filer is None:
            import subprocess
            tool = HERE / "atlas" / "atlas_manage.py"

            def filer(row, rec):
                raw = (f"RESTRICTION-AUDIT CLASSIFIED FLAG [{row['id']}] "
                       f"class={rec['class']} {row['source']}:"
                       f"{row['line']}\nENFORCED TEXT: "
                       f"{row['text'][:500]}\nEinstein verdict: "
                       f"{(rec.get('raw') or '')[:300]}\nFlag only - "
                       "corrections are Brian's; do not edit operative "
                       "text without his word.")
                res = subprocess.run(
                    [sys.executable, str(tool), "capture", "--actor",
                     "restriction-audit", "--title",
                     f"Restriction-audit {rec['class']}: "
                     f"{row['text'][:60]}",
                     "--context",
                     "restriction_audit.py classify-file (B55)",
                     "--raw", raw],
                    capture_output=True, text=True, timeout=120)
                if res.returncode != 0:
                    raise RuntimeError(res.stderr[:200])
                return res.stdout.strip()[:200]
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        for row, rec in batch:
            try:
                out = filer(row, rec)
            except Exception as e:  # noqa: BLE001
                # Uncertain: the capture may have landed before the
                # failure. Do NOT mark filed and do NOT continue the
                # batch; the next run must check for the capture
                # before re-filing (duplicate guard is the state
                # file, which only records confirmed filings).
                errors.append({"id": row["id"], "class": rec["class"],
                               "error": str(e)[:200],
                               "uncertain": True})
                break
            state["filed"].append(row["id"])
            sp.write_text(json.dumps(state, indent=1))
            filed.append({"id": row["id"], "class": rec["class"],
                          "capture": out})
    print(json.dumps({"landed": len(landed),
                      "flags_unfiled": len(flags),
                      "batch": [{"id": r["id"], "class": rec["class"]}
                                for r, rec in batch],
                      "filed": filed, "errors": errors,
                      "go": go}, indent=1))
    print("RESTRICTION_CLASSIFY_FILE_OK" if not errors
          else "RESTRICTION_CLASSIFY_FILE_UNCERTAIN")
    return 0 if not errors else 1


FIXTURE = """- NEVER send email (Brian, 2026-11-03: "never cold outreach"): warm only.
- ASSISTANT DEFAULT (provisional): never auto-delete backups.
- Do not touch the production table without a second check.
- This line is ordinary prose with nothing binding in it at all.
- short never
"""


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "AGENTS.md"
        f.write_text(FIXTURE)
        rows = extract([str(f)])
        classes = [r["pre_class"] for r in rows]
        assert classes == ["A-quoted", "B-labeled",
                           "C-no-quote-candidate"], classes
        assert rows[0]["quotes"] and "cold" in rows[0]["quotes"][0]
        cen = census(rows, deferral_counts([str(f)]))
        assert cen["total_clauses"] == 3, cen
        md = ratification_md(rows, cen)
        assert "C-no-quote candidates (showing 1 of 1)" in md
        assert "production table" in md
        # idempotent ids
        assert extract([str(f)])[0]["id"] == rows[0]["id"]
        # corpus-dir: operative files in, dead dirs out (B55 piece 2)
        (Path(td) / "weekly").mkdir()
        (Path(td) / "weekly" / "job.md").write_text(
            "- Never publish without Brian's explicit go on the item.\n")
        (Path(td) / "runonce").mkdir()
        (Path(td) / "runonce" / "dead.md").write_text(
            "- Never resurrect this one-shot body restriction line.\n")
        cps = corpus_paths(td)
        assert any(c.endswith("weekly/job.md") for c in cps), cps
        assert not any("runonce" in c for c in cps), cps
        assert corpus_paths(str(Path(td) / "nope")) == []
        # corpus-status: fresh / stale / drift / missing-manifest
        assert corpus_status(td)["status"] == "CORPUS_MISSING_MANIFEST"
        (Path(td) / "MEMORY.md").write_text("- Never invent a ruling.\n")
        man = {"pushed_at": datetime.now(timezone.utc).isoformat(),
               "files": {n: hashlib.sha256(
                   (Path(td) / n).read_bytes()).hexdigest()
                   for n in REQUIRED_CORPUS}}
        (Path(td) / MANIFEST_NAME).write_text(json.dumps(man))
        assert corpus_status(td)["status"] == "CORPUS_FRESH"
        old = datetime.now(timezone.utc).timestamp() - 30 * 86400
        man["pushed_at"] = datetime.fromtimestamp(
            old, timezone.utc).isoformat()
        (Path(td) / MANIFEST_NAME).write_text(json.dumps(man))
        assert corpus_status(td)["status"] == "CORPUS_STALE"
        man["pushed_at"] = datetime.now(timezone.utc).isoformat()
        (Path(td) / MANIFEST_NAME).write_text(json.dumps(man))
        (Path(td) / "AGENTS.md").write_text(FIXTURE + "edited\n")
        assert corpus_status(td)["status"] == "CORPUS_DRIFT"
        # lyra visibility (B55 piece 5): builder + injected writer
        title, body = lyra_report(cen)
        assert "3 clauses" in title and "A-quoted=1" in title, title
        assert "C-no-quote-candidate=1" in title, title
        seen = []
        assert report_to_lyra(cen, writer=lambda *a: seen.append(a)
                              or True)
        assert seen and seen[0][0] == "restriction-audit", seen
        def boom(*a):
            raise RuntimeError("table down")
        assert report_to_lyra(cen, writer=boom) is False
        assert lyra_status(rows=[])["status"] == "LYRA_MISSING"
        fresh = [{"id": 1, "created_at": datetime.now(timezone.utc)}]
        assert lyra_status(rows=fresh)["status"] == "LYRA_FRESH"
        stale = [{"id": 1, "created_at": datetime.fromtimestamp(
            datetime.now(timezone.utc).timestamp() - 30 * 86400,
            timezone.utc)}]
        assert lyra_status(rows=stale)["status"] == "LYRA_STALE"
        # classify queue (B55 piece 6): selection, prompt, parse
        cands = classify_candidates(rows, set(), set())
        assert [c["pre_class"] for c in cands] == [
            "A-quoted", "C-no-quote-candidate"], cands
        assert classify_candidates(
            rows, {rows[0]["id"]}, {rows[2]["id"]}) == []
        prompt = build_classify_prompt(rows[0])
        assert "CLASS: <one class" in prompt and "cold" in prompt
        assert "A-supported" in prompt and "R-reverse" in prompt
        assert parse_class("CLASS: B-widened\nEVIDENCE: x") == "B-widened"
        assert parse_class("I think B-widened") is None
        assert parse_class("CLASS: maybe\nEVIDENCE: x") is None
        # classify-file (B55 piece 7): flag classes only, idempotent
        landed = [{"id": rows[0]["id"], "class": "B-widened"},
                  {"id": rows[2]["id"], "class": "A-supported"},
                  {"id": "ra-ghost", "class": "R-reverse"},
                  {"id": rows[1]["id"], "class": "ERROR"}]
        flags = classify_flag_rows(rows, landed, set())
        assert [r["id"] for r, _ in flags] == [rows[0]["id"]], flags
        assert classify_flag_rows(
            rows, landed, {rows[0]["id"]}) == []
        # ratification with final classes (B55 piece 55): flagged
        # classes listed in full, counts + unclassified honest
        fmd = ratification_md(rows, cen, final={
            rows[0]["id"]: "B-widened", rows[2]["id"]: "C-no-quote"})
        assert "Final classes (2 of 3 classified, 1 unclassified)" in fmd
        assert "B-widened=1" in fmd and "C-no-quote=1" in fmd
        assert "## B-widened (all 1)" in fmd
        assert "## C-no-quote (all 1)" in fmd
        assert "cold" in fmd  # Brian's quoted words shown for B-widened
        assert "C-no-quote candidates" not in fmd
    print("RESTRICTION_AUDIT_SELFTEST_OK")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("extract", "sweep", "ratify"):
        p = sub.add_parser(name)
        p.add_argument("--path", action="append", default=[],
                       help="operative-text file (repeatable)")
        p.add_argument("--log", action="append", default=[],
                       help="run-log file for deferral counts")
        p.add_argument("--corpus-dir", default=None,
                       help="collector corpus dir; sweeps its operative "
                            "*.md files (skips _archive/_invalid/runonce)")
        if name == "sweep":
            p.add_argument("--file-captures", action="store_true")
            p.add_argument("--capture-limit", type=int, default=5)
            p.add_argument("--no-lyra", action="store_true",
                           help="skip the clerk_checkins report")
    pl = sub.add_parser("lyra-status")
    pl.add_argument("--max-age-days", type=float, default=9)
    pc = sub.add_parser("corpus-status")
    pc.add_argument("--corpus-dir", required=True)
    pc.add_argument("--max-age-days", type=float, default=8)
    pq = sub.add_parser("classify-queue")
    pq.add_argument("--limit", type=int, default=5)
    pq.add_argument("--dispatch", action="store_true",
                    help="send the batch to Einstein via REAP "
                         "(default: dry-run packets only)")
    sub.add_parser("classify-collect")
    sub.add_parser("classify-status")
    pf = sub.add_parser("classify-file")
    pf.add_argument("--limit", type=int, default=5)
    pf.add_argument("--go", action="store_true",
                    help="file the captures (default: dry-run list)")
    sub.add_parser("selftest")
    args = ap.parse_args()
    if args.cmd == "selftest":
        return selftest()
    if args.cmd == "classify-queue":
        return classify_queue(args.limit, dispatch=args.dispatch)
    if args.cmd == "classify-collect":
        return classify_collect()
    if args.cmd == "classify-status":
        return classify_status()
    if args.cmd == "classify-file":
        return classify_file(args.limit, go=args.go)
    if args.cmd == "lyra-status":
        st = lyra_status(args.max_age_days)
        print(json.dumps(st, indent=1, default=str))
        print(st["status"])
        return 0 if st["status"] == "LYRA_FRESH" else 1
    if args.cmd == "corpus-status":
        st = corpus_status(args.corpus_dir, args.max_age_days)
        print(json.dumps(st, indent=1))
        print(st["status"])
        return 0 if st["status"] == "CORPUS_FRESH" else 1
    paths = list(args.path)
    if args.corpus_dir:
        # B55 piece 3: a stale corpus must be loud in the sweep log,
        # never silently swept as if current. Sweep still runs.
        print(json.dumps(corpus_status(args.corpus_dir)))
        paths += corpus_paths(args.corpus_dir)
    if not paths:
        paths = default_paths()
    if args.cmd == "extract":
        rows = extract(paths)
        print(json.dumps(census(rows, deferral_counts(args.log)), indent=1))
        return 0
    return run_sweep(paths, args.log,
                     getattr(args, "file_captures", False),
                     getattr(args, "capture_limit", 5),
                     lyra=not getattr(args, "no_lyra", False))


if __name__ == "__main__":
    sys.exit(main())
