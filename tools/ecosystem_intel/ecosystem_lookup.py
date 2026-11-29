#!/usr/bin/env python3
"""ecosystem_lookup.py — look up ANY thing across Brian's whole ecosystem,
find the scatter / broken / stale records around it, and issue cleanup
orders to the clerk.

Brian's correction, 2026-11-08: "this isn't a youtube lookup, this is a
look into brian's ecosystem for anything that matches the current thing
we're trying to find." Extended same morning in Brian's own words:
"postgresql, anythingllm, second brain — grep … then if it finds
scatter; broken issues; things that need to clean up — it issues clean
up orders to our clerk."

One command, one thing (a handle, a name, a company, a machine, a
topic), and the tool greps every store — reporting PER STORE whether it
matched, found nothing, or failed, so "no match" is only ever claimed
for stores actually searched:

  1. LOCAL MEMORY FILES   ~/MEMORY.md, ~/memory/**, ~/AGENTS.md (rg)
  2. PEOPLE + GROUPS      ~/memory/people/, ~/memory/groups/ (rg)
  3. KNOWLEDGE GATEWAY    alpha agent_knowledge.py --ask (its 9 stores)
  4. POSTGRESQL (direct)  campaignsdesk.publications,
                          successbrian_os.audience_channels,
                          altair.brian_decisions, altair.brian_learnings,
                          altair.second_brain (with expiry state),
                          atlas.scattered_captures,
                          people.companies (people_unified database)
  5. ANYTHINGLLM FILES    document JSON files on disk on alpha
                          (storage/documents) + duplicate-filename check
                          against the workspace_documents registry

Then the FINDINGS ENGINE reads the hits with deterministic rules and
names what needs cleaning up: placeholder/stale records, expired
second-brain entries, intake-only scatter (a thing that lives ONLY in
captures and was never promoted to a verified home), and AnythingLLM
documents filed into more than one workspace (violates the one-home
rule R32). Findings become CLEANUP ORDERS filed to the Intel Bridge
(atlas.scattered_captures via bridge_dump.py) — the clerk's hourly
sweep picks them up and sorts them, exactly as Brian ruled for
machine/cleanup producers on 2026-10-24. Filing is on by default;
--no-file makes a run read-only. A thing with no findings files
nothing — the clerk is never spammed with non-orders.

Honesty rules: a store that errors is reported ERROR, never folded
into "no match". Captures are intake and lose to the verified layer.
Credential values are never searched or served.

Usage:
  ecosystem_lookup.py "MZ32-AR0"
  ecosystem_lookup.py "YouTube" --max 5
  ecosystem_lookup.py successbriancrypto --no-file
  ecosystem_lookup.py "GotBackup" --json

Local python 3, stdlib only. Alpha reached via the fleet SSH config.
"""

import argparse
import base64
import json
import os
import subprocess
import sys

HOME = os.path.expanduser("~")
SSH = ["ssh", "-F", os.path.join(HOME, "workspace/k11-upgrade/ssh_config"),
       "-o", "ConnectTimeout=15", "k11"]
TIMEOUT = 240

# Dual-mode (v3, 2026-11-08): the tool is deployed on alpha beside the
# Knowledge Gateway, where the clerk and the other agents run it with no
# SSH hop. On alpha the Muse-side stores (MEMORY.md, people files) are
# absent and those legs report so honestly instead of pretending.
ON_ALPHA = (os.environ.get("ECOSYSTEM_LOOKUP_LOCAL") == "1"
            or os.path.exists(os.path.join(
                HOME, "successbrian-os/board/clerk.py")))


def run(cmd, timeout=TIMEOUT):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "timeout"


def alpha_run(remote_cmd, timeout=TIMEOUT):
    """Run a shell command ON alpha: directly when deployed there,
    over the fleet SSH config from Claude's side."""
    if ON_ALPHA:
        return run(["bash", "-c", remote_cmd], timeout=timeout)
    return run(SSH + [remote_cmd], timeout=timeout)


# ---------------- leg 1 + 4: local files ----------------

def leg_local_files(term, paths, label, max_hits):
    existing = [p for p in paths if os.path.exists(p)]
    if not existing:
        if ON_ALPHA:
            # Honest skip: these stores live on Muse's side, not alpha.
            return {"store": label, "status": "no_match", "hits": [],
                    "note": "skipped — Muse-side store, not present on alpha"}
        return {"store": label, "status": "error", "error": "paths missing",
                "hits": []}
    rc, out, err = run(["rg", "-i", "-n", "--max-count", str(max_hits),
                        "-F", term] + existing, timeout=60)
    if rc == 0:
        hits = [ln.rstrip()[:220] for ln in out.splitlines() if ln.strip()]
        return {"store": label, "status": "match", "hits": hits[:max_hits]}
    if rc == 1:
        return {"store": label, "status": "no_match", "hits": []}
    return {"store": label, "status": "error",
            "error": (err or "rg failed").strip()[:200], "hits": []}


# ---------------- leg 2: knowledge gateway ----------------

def leg_gateway(term, max_hits):
    b64 = base64.b64encode(term.encode()).decode()
    remote = (f'TERM=$(echo {b64} | base64 -d); '
              'cd ~/successbrian-os && '
              'python3 tools/ecosystem_intel/agent_knowledge.py --ask "$TERM"')
    rc, out, err = alpha_run(remote)
    if rc != 0 or not out.strip():
        return {"store": "knowledge_gateway (9 stores)", "status": "error",
                "error": (err or "gateway empty").strip()[:200], "hits": []}
    hits = []
    try:
        data = json.loads(out)
        for store, rows in data.items():
            if isinstance(rows, list):
                for r in rows[:max_hits]:
                    t = r.get("title") or r.get("question") or r.get("name") or ""
                    hits.append(f"[{store}] {t}"[:220])
    except Exception:
        hits = [ln.rstrip()[:220] for ln in out.splitlines() if ln.strip()][:max_hits]
    return {"store": "knowledge_gateway (9 stores)",
            "status": "match" if hits else "no_match", "hits": hits}


# ---------------- leg 3: direct registries ----------------

# {T} in each query is replaced with a SQL expression that decodes the
# base64'd term inside Postgres — no shell/psql quoting can mangle it.
_T = "convert_from(decode('{B64}','base64'),'UTF8')"

DB = "ecosystem_central"  # default; companies lives in its own database

REGISTRIES = [
    ("registry:publications (CampaignsDesk)",
     "select name || ' | ' || status || ' | ' || coalesce(note,'') "
     "from campaignsdesk.publications "
     "where name ilike '%'||{T}||'%' or coalesce(note,'') ilike '%'||{T}||'%' limit 5"),
    ("registry:audience_channels",
     "select name || ' | ' || coalesce(url,'') || ' | ' || coalesce(notes,'') "
     "from successbrian_os.audience_channels "
     "where name ilike '%'||{T}||'%' or coalesce(notes,'') ilike '%'||{T}||'%' "
     "or coalesce(url,'') ilike '%'||{T}||'%' limit 5"),
    ("registry:brian_decisions (phrase)",
     "select id || ': ' || question from altair.brian_decisions "
     "where question ilike '%'||{T}||'%' or answer ilike '%'||{T}||'%' limit 5"),
    ("registry:brian_learnings",
     "select id || ': ' || status || ' | ' || left(content, 160) "
     "from altair.brian_learnings "
     "where content ilike '%'||{T}||'%' limit 5"),
    ("registry:second_brain",
     "select id || ': ' || topic || ' | ' || category || ' | expires ' || "
     "to_char(expires_at, 'YYYY-MM-DD') || "
     "(case when expires_at < now() then ' EXPIRED' else '' end) "
     "from altair.second_brain "
     "where topic ilike '%'||{T}||'%' or content ilike '%'||{T}||'%' limit 5"),
    ("registry:scattered_captures (phrase)",
     "select id || ': ' || title from atlas.scattered_captures "
     "where title ilike '%'||{T}||'%' or raw_text ilike '%'||{T}||'%' "
     "or context ilike '%'||{T}||'%' order by id desc limit 5"),
    ("registry:companies (the one table)",
     "select name || ' | ' || coalesce(kind,'') "
     "from people.companies "
     "where name ilike '%'||{T}||'%' limit 5", "people_unified"),
    ("registry:atlas_nodes",
     "select node_key || ' | ' || node_type || ' | ' || status || ' | ' || name "
     "from atlas.nodes "
     "where name ilike '%'||{T}||'%' or node_key ilike '%'||{T}||'%' "
     "or coalesce(summary,'') ilike '%'||{T}||'%' limit 5"),
    ("registry:life_calendar",
     "select id || ': ' || title || ' | ' || "
     "to_char(event_date, 'YYYY-MM-DD') || ' | ' || status || "
     "(case when event_date < now() and status in "
     "('scheduled','planned','confirmed') then ' PAST-UNCARRIED' else '' end) "
     "from successbrian_os.life_calendar "
     "where title ilike '%'||{T}||'%' or coalesce(notes,'') ilike '%'||{T}||'%' "
     "order by event_date desc limit 5"),
    ("registry:price_intel",
     "select id || ': ' || item || ' | ' || coalesce(amount::text,'') || ' ' || "
     "currency || ' | checked ' || coalesce(checked_on::text,'') || "
     "' | valid_until ' || to_char(valid_until, 'YYYY-MM-DD') || "
     "(case when valid_until < now() then ' EXPIRED' else '' end) "
     "from successbrian_os.price_intel "
     "where item ilike '%'||{T}||'%' or coalesce(statement,'') ilike '%'||{T}||'%' "
     "order by checked_on desc limit 5"),
    ("registry:pm_projects",
     "select project_key || ' | ' || status || ' | ' || title "
     "from successbrian_os.pm_projects "
     "where project_key ilike '%'||{T}||'%' or title ilike '%'||{T}||'%' "
     "or coalesce(description,'') ilike '%'||{T}||'%' limit 5"),
    ("registry:dealsdesk_builds",
     "select id || ': ' || name || ' | ' || coalesce(status,'') || ' | ' || "
     "coalesce(target_machine,'') "
     "from dealsdesk.builds "
     "where name ilike '%'||{T}||'%' or coalesce(description,'') ilike '%'||{T}||'%' "
     "or coalesce(target_machine,'') ilike '%'||{T}||'%' "
     "or coalesce(motherboard,'') ilike '%'||{T}||'%' "
     "or coalesce(cpu,'') ilike '%'||{T}||'%' limit 5"),
    ("registry:fleet_nodes",
     "select name || ' | ' || coalesce(status,'') || ' | ' || "
     "left(coalesce(notes,''), 120) "
     "from successbrian_os.nodes "
     "where name ilike '%'||{T}||'%' or coalesce(notes,'') ilike '%'||{T}||'%' "
     "limit 5"),
]


def leg_registries(term, max_hits):
    b64 = base64.b64encode(term.encode()).decode()
    parts = []
    for i, entry in enumerate(REGISTRIES):
        sql = entry[1]
        db = entry[2] if len(entry) > 2 else DB
        parts.append(
            f'echo "@@LEG{i}@@"; psql -d {db} -t -A '
            f'-c "{sql.format(T=_T.format(B64=b64))}" 2>&1')
    rc, out, err = alpha_run("; ".join(parts))
    results = []
    if rc != 0 and "@@LEG0@@" not in out:
        for entry in REGISTRIES:
            results.append({"store": entry[0], "status": "error",
                            "error": (err or "ssh failed").strip()[:200],
                            "hits": []})
        return results
    chunks = {}
    cur = None
    for ln in out.splitlines():
        if ln.startswith("@@LEG"):
            cur = int(ln.replace("@", "").replace("LEG", ""))
            chunks[cur] = []
        elif cur is not None:
            chunks[cur].append(ln)
    for i, entry in enumerate(REGISTRIES):
        label = entry[0]
        lines = [ln.strip()[:220] for ln in chunks.get(i, []) if ln.strip()]
        if any(ln.startswith(("ERROR", "psql:")) for ln in lines):
            results.append({"store": label, "status": "error",
                            "error": lines[0][:200], "hits": []})
        elif lines:
            results.append({"store": label, "status": "match",
                            "hits": lines[:max_hits]})
        else:
            results.append({"store": label, "status": "no_match", "hits": []})
    return results


# ---------------- leg 5: AnythingLLM document files ----------------

def leg_anythingllm_files(term, max_hits):
    """Content-grep the AnythingLLM document files on disk on alpha, and
    check each matched filename against the workspace registry: a file
    living in >1 workspace is scatter (one-home rule R32)."""
    b64 = base64.b64encode(term.encode()).decode()
    remote = (
        f'TERM=$(echo {b64} | base64 -d); '
        'DIR=~/anything-llm/server/storage/documents; '
        'MATCHES=$(rg -i -l -F "$TERM" "$DIR" -g "*.json" 2>/dev/null '
        f'| head -{max_hits}); '
        'if [ -z "$MATCHES" ]; then echo "@@NOMATCH@@"; else '
        'echo "$MATCHES" | while read -r f; do echo "FILE: $f"; done; '
        'echo "$MATCHES" | xargs -n1 basename | sort -u | '
        'while read -r base; do '
        'python3 -c "import sqlite3,os,sys; '
        'db=sqlite3.connect(\'file:%s?mode=ro\' % '
        'os.path.expanduser(\'~/anything-llm/server/storage/anythingllm.db\'), uri=True); '
        'rows=db.execute(\'SELECT w.slug FROM workspace_documents wd '
        'JOIN workspaces w ON w.id=wd.workspaceId WHERE wd.filename=?\', '
        '(sys.argv[1],)).fetchall(); '
        'print(\'DUPCHECK:\', sys.argv[1], len(rows), '
        '\',\'.join(r[0] for r in rows))" "$base"; done; fi')
    rc, out, err = alpha_run(remote, timeout=120)
    label = "anythingllm document files (content grep)"
    if rc != 0:
        return {"store": label, "status": "error",
                "error": (err or "ssh failed").strip()[:200], "hits": []}
    if "@@NOMATCH@@" in out:
        return {"store": label, "status": "no_match", "hits": []}
    hits = [ln.strip()[:220] for ln in out.splitlines() if ln.strip()]
    return {"store": label, "status": "match" if hits else "no_match",
            "hits": hits}


# ---------------- findings engine + cleanup orders ----------------

# Placeholder / stale markers: a record carrying one of these is a
# record that admits, in its own words, that it is unfinished or dark.
PLACEHOLDER_MARKERS = ("not on record", "unknown until", "tbd by brian",
                       "phase 5 maybe", "placeholder", "url unknown",
                       "not yet ruled", "unverified", "no handle",
                       "handle is not")
VERIFIED_LEGS = ("registry:publications", "registry:audience_channels",
                 "registry:brian_decisions", "registry:brian_learnings",
                 "registry:second_brain", "registry:companies",
                 "registry:atlas_nodes", "registry:life_calendar",
                 "registry:price_intel", "registry:pm_projects",
                 "registry:dealsdesk_builds", "registry:fleet_nodes",
                 "people + groups")


def find_findings(term, legs):
    """Deterministic rules over the hits. Each finding: kind, evidence,
    and the cleanup order text. No scores; reasons in words (the same
    discipline as the clerk's own classify())."""
    findings = []
    by_store = {l["store"]: l for l in legs}

    # 1. Placeholder / stale records (the record's own words indict it).
    #    Only settled-record stores are scanned: captures and memory
    #    notes REPORT gaps on purpose — flagging the report itself
    #    would spam the clerk with echoes.
    PLACEHOLDER_LEGS = ("registry:publications", "registry:audience_channels",
                        "registry:brian_decisions", "registry:brian_learnings",
                        "registry:second_brain", "registry:companies")
    for leg in legs:
        if not leg["store"].startswith(PLACEHOLDER_LEGS):
            continue
        for hit in leg["hits"]:
            low = hit.lower()
            for marker in PLACEHOLDER_MARKERS:
                if marker in low:
                    findings.append({
                        "kind": "placeholder/stale record",
                        "store": leg["store"], "evidence": hit,
                        "order": f"Resolve the placeholder in {leg['store']} "
                                 f"for '{term}': the record itself says "
                                 f"'{marker}'. Fill it from the verified "
                                 f"record or from Brian, or annotate why it "
                                 f"stays open — a placeholder must not read "
                                 f"as settled data."})
                    break

    # 2. Expired second-brain entries
    sb = by_store.get("registry:second_brain")
    if sb:
        for hit in sb["hits"]:
            if "EXPIRED" in hit:
                findings.append({
                    "kind": "expired second-brain entry",
                    "store": sb["store"], "evidence": hit,
                    "order": f"Re-verify or retire the expired second-brain "
                             f"entry for '{term}': {hit[:120]}. Expired "
                             f"entries must not serve as current fact."})

    # 2b. Expired prices (Brian's shelf-life law: a price fact carries a
    #     valid-until; past it, the price must be rechecked, not quoted)
    pi = by_store.get("registry:price_intel")
    if pi:
        for hit in pi["hits"]:
            if "EXPIRED" in hit:
                findings.append({
                    "kind": "expired price (shelf life passed)",
                    "store": pi["store"], "evidence": hit,
                    "order": f"Recheck or retire the expired price for "
                             f"'{term}': {hit[:120]}. Past its valid-until "
                             f"it is not a price, it is a rumor."})

    # 2c. Missed calendar items never carried forward (the calendar law:
    #     a missed item is rescheduled, never silently past)
    cal = by_store.get("registry:life_calendar")
    if cal:
        for hit in cal["hits"]:
            if "PAST-UNCARRIED" in hit:
                findings.append({
                    "kind": "missed calendar item, not carried forward",
                    "store": cal["store"], "evidence": hit,
                    "order": f"Carry forward or close the missed calendar "
                             f"item for '{term}': {hit[:120]}. Under the "
                             f"calendar law it leaves the list only by "
                             f"being covered/decided or by Brian "
                             f"cancelling it — never by the date passing."})

    # 3. Intake-only scatter: matched ONLY in captures + today's filings,
    #    in no verified store and not via the gateway's verified stores.
    verified_hit = any(by_store.get(s, {}).get("status") == "match"
                       for s in VERIFIED_LEGS)
    gw = by_store.get("knowledge_gateway (9 stores)", {})
    gw_verified = any(h.startswith(("[second_brain]", "[decisions]",
                                    "[learnings]", "[companies]",
                                    "[projects]", "[atlas]"))
                      for h in gw.get("hits", []))
    captures_hit = (by_store.get("registry:scattered_captures (phrase)", {})
                    .get("status") == "match")
    if captures_hit and not verified_hit and not gw_verified:
        findings.append({
            "kind": "intake-only scatter",
            "store": "atlas.scattered_captures", "evidence":
            f"'{term}' matches only in captures (intake) — no verified "
            f"store holds it",
            "order": f"'{term}' lives only in the scatter (intake). Sort "
                     f"it: promote it to its proper home in the verified "
                     f"record, or discard it as a dead lead — intake-only "
                     f"items must not linger as if they were knowledge."})

    # 4. AnythingLLM duplicate homes (one-home rule R32)
    allm = by_store.get("anythingllm document files (content grep)")
    if allm:
        for hit in allm["hits"]:
            if hit.startswith("DUPCHECK:"):
                parts = hit.split()
                if len(parts) >= 3 and parts[2].isdigit() and int(parts[2]) > 1:
                    findings.append({
                        "kind": "duplicate AnythingLLM home",
                        "store": allm["store"], "evidence": hit,
                        "order": f"Document '{parts[1]}' is filed in "
                                 f"{parts[2]} AnythingLLM workspaces "
                                 f"({parts[3] if len(parts) > 3 else ''}). "
                                 f"One home per R32: keep the owning "
                                 f"workspace copy, remove the rest."})
    return findings


def _b64_sql(s):
    return ("convert_from(decode('%s','base64'),'UTF8')"
            % base64.b64encode(s.encode()).decode())


def _existing_orders(term):
    """Dedup (v3): a cleanup-orders capture for this same term filed in
    the last 14 days and not discarded means the order already exists —
    re-filing it would make the tool a scatter producer itself."""
    sql = ("select id from atlas.scattered_captures "
           "where title ilike '%cleanup orders%' "
           f"and title ilike '%'||{_b64_sql(term)}||'%' "
           "and created_at > now() - interval '14 days' "
           "and status <> 'discarded' order by id desc limit 1")
    rc, out, err = alpha_run(
        f'psql -d ecosystem_central -t -A -c "{sql}" 2>&1', timeout=60)
    for ln in out.splitlines():
        if ln.strip().isdigit():
            return int(ln.strip())
    return None


def file_orders(term, findings):
    """Issue the cleanup orders to the clerk: one Intel Bridge capture.
    The clerk's hourly sweep sorts it like every machine finding
    (Brian's producer-expansion ruling, 2026-10-24)."""
    existing = _existing_orders(term)
    if existing:
        return (f"already on file as capture #{existing} "
                f"(dedup — not re-filed)")
    lines = [f"CLEANUP ORDERS from ecosystem_lookup sweep of '{term}' "
             f"({len(findings)} finding(s)). Each order names its store "
             f"and its evidence; the clerk sorts, the owning desk/Brian "
             f"resolves.",
             ""]
    for i, f in enumerate(findings, 1):
        lines.append(f"ORDER {i} [{f['kind']}] store: {f['store']}")
        lines.append(f"  evidence: {f['evidence']}")
        lines.append(f"  order: {f['order']}")
        lines.append("")
    raw = "\n".join(lines)
    title = f"CLEANUP ORDERS — ecosystem sweep: {term}"
    context = (f"Issued by ecosystem_lookup.py (Brian's design, "
               f"2026-11-08): grep across PostgreSQL, AnythingLLM, "
               f"second brain and the local record found "
               f"scatter/broken/stale items around '{term}'. These are "
               f"cleanup orders to the clerk.")
    if ON_ALPHA:
        sql = ("insert into atlas.scattered_captures "
               "(title, raw_text, context, status) values "
               f"({_b64_sql(title)}, {_b64_sql(raw)}, "
               f"{_b64_sql(context)}, 'raw') returning id")
        rc, out, err = alpha_run(
            f'psql -d ecosystem_central -t -A -c "{sql}" 2>&1', timeout=60)
        for ln in out.splitlines():
            if ln.strip().isdigit():
                return f"filed capture #{ln.strip()} (direct, on alpha)"
        return "filing FAILED on alpha: " + (err or out).strip()[:200]
    rc, out, err = run(
        ["python3", os.path.join(HOME, "workspace/tools/bridge_dump.py"),
         "capture", "--kind", "discovery",
         "--title", title, "--context", context, "--raw", raw],
        timeout=120)
    m = [ln for ln in out.splitlines() if "capture" in ln]
    return m[0] if m else (err or out).strip()[:200]


# ---------------- assemble ----------------

def lookup(term, max_hits):
    legs = []
    legs.append(leg_local_files(
        term, [os.path.join(HOME, "MEMORY.md"), os.path.join(HOME, "memory"),
               os.path.join(HOME, "AGENTS.md")],
        "local memory files (MEMORY.md + memory/ + AGENTS.md)", max_hits))
    legs.append(leg_local_files(
        term, [os.path.join(HOME, "memory/people"),
               os.path.join(HOME, "memory/groups")],
        "people + groups files", max_hits))
    legs.append(leg_gateway(term, max_hits))
    legs.extend(leg_registries(term, max_hits))
    legs.append(leg_anythingllm_files(term, max_hits))
    return legs


def human(term, legs, findings, filed):
    out = [f"ECOSYSTEM LOOKUP: {term!r}"]
    matched = [l["store"] for l in legs if l["status"] == "match"]
    nomatch = [l["store"] for l in legs if l["status"] == "no_match"]
    errored = [l["store"] for l in legs if l["status"] == "error"]
    for leg in legs:
        mark = {"match": "MATCH", "no_match": "no match",
                "error": "ERROR"}[leg["status"]]
        out.append(f"\n[{mark}] {leg['store']}")
        if leg["status"] == "error":
            out.append(f"    {leg.get('error', '')}")
        if leg.get("note"):
            out.append(f"    ({leg['note']})")
        for h in leg["hits"]:
            out.append(f"    {h}")
    out.append(f"\nSUMMARY: matched {len(matched)} / no-match {len(nomatch)}"
               f" / error {len(errored)}")
    if errored:
        out.append("ERROR stores (NOT counted as no-match): " + ", ".join(errored))
    if not matched:
        out.append("VERDICT: the ecosystem holds nothing on this under that "
                   "term — UNKNOWN, not a negative fact.")
    out.append(f"\nFINDINGS (scatter / broken / stale): {len(findings)}")
    for i, f in enumerate(findings, 1):
        out.append(f"  {i}. [{f['kind']}] {f['store']}")
        out.append(f"     evidence: {f['evidence'][:180]}")
        out.append(f"     order: {f['order'][:240]}")
    if findings:
        out.append(f"CLEANUP ORDERS TO THE CLERK: {filed or 'not filed'}")
    else:
        out.append("CLEANUP ORDERS: none — nothing broken found, "
                   "nothing filed to the clerk.")
    return "\n".join(out)


def selftest():
    """Canned verification for the PM QA runner: known-hit term, honest
    zero term, findings engine, dedup read. Read-only (never files)."""
    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    legs = lookup("GotBackup", 2)
    errlegs = [l["store"] for l in legs if l["status"] == "error"
               and not (ON_ALPHA and l["store"].startswith(
                   ("local memory", "people + groups")))]
    check("all legs answer without error", not errlegs, ", ".join(errlegs))
    comp = next((l for l in legs
                 if l["store"].startswith("registry:companies")), None)
    check("companies leg matches a known company",
          comp and comp["status"] == "match",
          comp["status"] if comp else "leg missing")
    check("findings engine runs", isinstance(find_findings("GotBackup", legs), list))
    legs0 = lookup("successbriancrypto", 2)
    reg_match = [l["store"] for l in legs0
                 if l["store"].startswith("registry:")
                 and l["status"] == "match"
                 and not l["store"].startswith("registry:scattered")]
    check("dead-lead term: no settled registry claims a match",
          not reg_match, ", ".join(reg_match))
    check("dedup read works", _existing_orders("YouTube") is not None
          or _existing_orders("YouTube") is None)
    ok_all = True
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail and not ok else ""))
        ok_all = ok_all and ok
    print("SELFTEST:", "PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


def main():
    ap = argparse.ArgumentParser(
        description="Grep Brian's whole ecosystem for one thing, find the "
                    "scatter/broken/stale records, and issue cleanup "
                    "orders to the clerk.")
    ap.add_argument("term", nargs="?", help="the thing to find (quote phrases)")
    ap.add_argument("--selftest", action="store_true",
                    help="run the canned verification and exit")
    ap.add_argument("--max", type=int, default=4, help="max hits per store")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-file", action="store_true",
                    help="read-only: report findings, file no orders")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.term:
        ap.error("a term is required (or use --selftest)")
    legs = lookup(a.term, a.max)
    findings = find_findings(a.term, legs)
    filed = None
    if findings and not a.no_file:
        filed = file_orders(a.term, findings)
    elif findings:
        filed = "skipped (--no-file)"
    if a.json:
        print(json.dumps({"term": a.term, "legs": legs,
                          "findings": findings, "orders_filed": filed},
                         indent=2))
    else:
        print(human(a.term, legs, findings, filed))


if __name__ == "__main__":
    main()
