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
Einstein-or-better judgment pass (spec A5) — a later piece; this tool
never claims it. The audit NEVER edits or deletes operative text:
flags are reported, corrections are Brian's.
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


def ratification_md(rows, cen, limit=40):
    cands = [r for r in rows if r["pre_class"] == "C-no-quote-candidate"]
    lines = [
        f"# Restriction ratification list — {cen['generated']}",
        "",
        "Weekly list (Brian 2026-11-28 11:19). Deterministic pre-classes "
        "only; final A/B/C/R judgment is the Einstein-or-better pass. "
        "Keep/strike is Brian's — this file edits nothing.",
        "",
        f"Clauses: {cen['total_clauses']}  by pre-class: "
        + ", ".join(f"{k}={v}" for k, v in sorted(cen['by_pre_class'].items())),
        "Deferral markers: "
        + ", ".join(f"{k}={v}" for k, v in cen['deferral_markers'].items()),
        "",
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
    body = ("ratification list: tools/restriction_audit/ratification/"
            "LATEST.md; final A/B/C/R classification still owed "
            "(Einstein-or-better pass); capture filing stays off "
            "until classification filtering lands")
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
    md = ratification_md(rows, cen)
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
    sub.add_parser("selftest")
    args = ap.parse_args()
    if args.cmd == "selftest":
        return selftest()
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
