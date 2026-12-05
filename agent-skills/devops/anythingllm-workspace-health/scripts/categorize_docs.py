#!/usr/bin/env python3
"""Categorize unique AnythingLLM custom-documents by digest priority bucket.

Companion to dedup_categorize.py. dedup_categorize.py answers "how much
duplication?"; THIS script answers "what actually lives here, grouped by the
priority order the deep-digest workflow reads in?" so a session can pick its
next read batch without hand-scanning ~1,900 unique names.

Usage:
    python3 categorize_docs.py [custom-documents-dir]

Why a separate script: the deep-digest reading order (see
references/anythingllm-intelligence-extraction.md, "Phase 2: Prioritize by
Value") is keyword-driven — contactflowcrm, mavity, agent architecture, texit,
doughdiamonds, intel dossiers, research, etc. Grouping the deduped basenames
by those keywords surfaces the ~15 strategic docs from under the Mavity
"analyze_*/identify_*/propose_*" noise and the hundreds of re-ingested
daily-reflection copies.

NOTE: execute_code and python3 -c are blocked in cron jobs. Write this file
(or copy it) and run `python3 categorize_docs.py` from a terminal call.
"""
import os
import re
import sys
import collections

DIR = sys.argv[1] if len(sys.argv) > 1 else (
    "/home/successbrian/anything-llm/storage/documents/custom-documents/"
)

# Trailing uuid, 5-segment (8-4-4-4-12) or 4-segment (8-4-4-4) — same dual-regex
# as dedup_categorize.py (a naive single regex leaves the 4-segment tail on).
UUID5 = re.compile(r"^(.*)-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
UUID4 = re.compile(r"^(.*)-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}$")


def base(fn):
    s = fn[:-5]  # drop ".json"
    m = UUID5.match(s) or UUID4.match(s)
    return m.group(1) if m else s


files = [f for f in os.listdir(DIR) if f.endswith(".json")]
counts = collections.Counter(base(f) for f in files)

# Keyword -> bucket. Order matters: first match wins. Tune per session as new
# categories surface (e.g. a new skin, a new pipeline, a new project name).
CATEGORIES = {
    "contactflowcrm": ["contactflow", "cfcrm", "cf_crm", "clientforce"],
    "mavity": ["mavity"],
    "agent-architecture": ["agent", "a2a", "architecture", "orchestr", "gateway", "hermes", "profile"],
    "texit": ["texit"],
    "doughdiamonds": ["dough", "diamonds", "doughdiamonds"],
    "intel-dossier": ["dossier", "intel", "competitor", "competitive", "sio", "ghl", "sparky", "mlm"],
    "research": ["research", "analysis", "report"],
    "oliabo": ["oliabo"],
    "dealsdesk": ["dealsdesk", "deal-desk"],
    "ecosystem-bible": ["ecosystem", "bible", "manifest", "roadmap", "strategic", "operations", "quota", "soul", "agents.md"],
    "crypto": ["crypto", "streemz", "bitcoin", "btc"],
    "content": ["content", "seo", "blog", "article", "substack", "medium", "editorial"],
    "project": ["project", "build", "spec", "system", "dashboard", "crm", "platform"],
    "session-log": ["session", "dream", "reflection", "daily", "log", "history", "memory", "summary", "digest", "briefing"],
    "hardware": ["hardware", "gpu", "server", "ram", "cpu", "r730", "dl380", "proxmox", "storage"],
}

catmap = collections.defaultdict(list)
uncat = []

for name in sorted(counts.keys()):
    ln = name.lower()
    for cat, kws in CATEGORIES.items():
        if any(kw in ln for kw in kws):
            catmap[cat].append(name)
            break
    else:
        uncat.append(name)

print(f"TOTAL FILES: {len(files)}")
print(f"UNIQUE BASE NAMES: {len(counts)}")
print()

PRINT_CATS = ["contactflowcrm", "mavity", "agent-architecture", "texit",
              "doughdiamonds", "intel-dossier", "ecosystem-bible", "oliabo",
              "dealsdesk", "research", "crypto", "content", "project", "hardware"]
for cat in PRINT_CATS:
    names = catmap.get(cat, [])
    print(f"\n===== {cat.upper()} ({len(names)} unique) =====")
    for n in sorted(names):
        c = counts[n]
        print(f"  {n}" + (f"  [{c}x]" if c > 1 else ""))

print(f"\n===== SESSION-LOG/REFLECTION ({len(catmap.get('session-log', []))} unique) =====")
for n in sorted(catmap.get("session-log", []))[:80]:
    c = counts[n]
    print(f"  {n}" + (f"  [{c}x]" if c > 1 else ""))

print(f"\n===== UNCATEGORIZED ({len(uncat)} unique) =====")
for n in sorted(uncat):
    c = counts[n]
    print(f"  {n}" + (f"  [{c}x]" if c > 1 else ""))
