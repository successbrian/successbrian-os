#!/usr/bin/env python3
"""The Scatter Clerk — the board looks at new scatter entries daily.

Brian (2026-10-24): "every day the board should be looking at new
entries to the scatter — our clerk should be creating packets."

The clerk is a software role (the serious flow's build order starts
with 'packet builder in software'). The clerk looks THROUGH THE DAY,
every day (Brian: the 04:50-only cadence became an hourly sweep the
same morning he ordered the clerk — a capture should never wait
overnight to become a packet). On every pass, the clerk:

  1. Reads NEW raw captures from atlas.scattered_captures (a
     watermark guarantees each capture is packeted exactly once).
  2. Groups repeats: captures whose titles strongly overlap are one
     tangent said twice, so they share a packet.
  3. Builds each packet by packet law — it states WHY IT MATTERS,
     states THE DILEMMA, and asks MANY EASY QUESTIONS (never one big
     hard question; the complexity surfaces from the answer set).
  4. Files each packet as an atlas_task node whose details carry
     the full packet text in `question` — the exact field the board
     harness reads — so the packet is in the agenda the panel, the
     wave-2 closer, and the decider heartbeats already pull.
  5. Writes one decision-stream line per run that created packets.

The clerk never judges and never rules the scatter: promote / park /
discard stays Brian's SSB ruling. The board looks; the deciders
work the packet; the recommendation comes back through the stream.

WORKFLOW #3 — THE KEEPING WORKFLOW (Brian, 2026-10-25: "create
workflow #3"): the sort is now three-way. A capture that arrives
as INTEL (a research result from a requested lookup — a video
analyzed, a page read, a price checked) does not need judging
and is not a task to do: it needs to be KEPT. The clerk
files it as a document into its determined AnythingLLM workspace
(determine() + allm_embed, the R32 sanctioned home), marks the
capture wf3-kept with its workspace_slug, and creates NO board
packet. EXCEPTION (Brian, 2026-10-25): prices are database state,
not documents — a price capture's facts are extracted into
successbrian_os.price_intel rows instead, and no AnythingLLM
document is created for them. MIXED RULE (2026-11-15 repair):
that exception covers price OBSERVATIONS. A capture carrying
a substantial result body is a document that happens to carry
prices — it takes both branches (price points extracted AND
document filed); see SUBSTANCE_MIN_CHARS and file_wf3. If the filing cannot complete (workspace determined but
not yet created, embed failure), the kick-aside law applies: the
item goes to Workflow #2 as an atlas task for Altair, with the
reason — never forced, never silently dropped. Every kept filing
carries the clerk's one assessment — how long the info stays
valuable (a valid-until date in successbrian_os.wf3_filings);
each sweep, filings past their date resurface once as recheck
tasks for Altair (Brian, 2026-10-25: "a price should be
rechecked").
"""
import json
import os
import re
import sqlite3
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools"))
sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools/pm"))
sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools/atlas"))
import pm_core  # noqa: E402
import sbos_common  # noqa: E402
import allm_embed  # noqa: E402
import allm_workspaces as allm  # noqa: E402

ATLAS_PY = os.path.expanduser("~/successbrian-os/tools/atlas/atlas.py")
STATE = os.path.expanduser("~/successbrian-os/board/state/scatter_clerk.json")

# Held list for the unsorted intake tray (B26, check 532):
# resort_unsorted.py rewrites this snapshot wholesale on each
# run, so a filing into unsorted must hold-list itself here at
# filing time — otherwise the tray holds an unaccounted doc
# until the next resort run and check 532 fails on it.
HELD_LIST = os.path.expanduser(
    "~/backups/clerk-filing-repair-20261109/held-list.json")

# THE CLERK SORTS (Brian, 2026-10-25: "things should be sorted by
# the clerk"). Every capture is classified BY THE CLERK — the
# role's one-sentence definition ("the clerk looks at a mess and
# puts it in one stack or another") applied to all three stacks.
# Producer stamps and title tags are EVIDENCE the clerk weighs,
# never the verdict: no producer sorts its own filing.
#
# THE ONLY ASSESSMENT IS SHELF LIFE (Brian, 2026-10-25: "the only
# thing it needs to assess is how long that info is valuable. a
# price should be rechecked"). The clerk does NOT grade intel —
# no score of worth, no tally of merit. It makes exactly one
# assessment about a kept item: HOW LONG THE INFO STAYS VALUABLE.
# That goes on the filing as a valid-until date, and when the
# date passes the item resurfaces as a recheck task for Altair
# (Workflow #2). The routing rule itself is stated in words, not
# arithmetic: an item is KEPT when it arrives as a finished
# result — it declares itself one (a filing tag or the producer's
# lookup stamp) AND it carries the work (a fleshed-out result
# body or its source). Everything else goes to the board:
# judgment is the safe default.
INTEL_MARKER = "INTEL dump"

# FIGURES DECLARATION (Brian, 2026-12-02): a producer filing
# research intel stamps FIGURES-NOT-PRICES in the capture context
# (bridge_dump --kind intel does this). It declares: the dollar
# amounts in this filing are reported FIGURES (a bill's cost, a
# company's sales), not price observations. A declared filing is
# reference intel, full stop — the price scan never runs on it.
# The one override is the producer's own positive declaration the
# other way: a PRICE: title outranks the stamp.
FIGURES_MARKER = "FIGURES-NOT-PRICES"

# Shelf-life windows in days, by intel kind. The PRINCIPLE is
# Brian's (assess only how long the info is valuable; prices get
# rechecked). The NUMBERS are operating defaults, tunable in one
# place — they are not Brian-ruled figures.
SHELF_LIFE_DAYS = {
    "price": 7,
    "page": 90,
    "video": 180,
    "reference": 90,
}

# MIXED-CAPTURE SUBSTANCE THRESHOLD (2026-11-15 repair): a
# capture whose body is a fleshed-out result at or above this
# many characters is a DOCUMENT that may also carry prices —
# never a pure price observation. Below it, a price capture is
# a price capture (Brian's rule: prices are database state).
# Operating default, tunable here — not a Brian-ruled figure.
# Caught by captures #1834/#1836 (2026-11-15): an 8.5k-char
# research package and a filing receipt were both swallowed by
# the price branch on title/body price signals alone, and the
# documents were never filed.
SUBSTANCE_MIN_CHARS = 1200

FILINGS_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.wf3_filings (
    capture_id INT PRIMARY KEY,
    workspace_slug TEXT NOT NULL,
    doc_filename TEXT NOT NULL,
    kind TEXT NOT NULL,
    checked_on DATE,
    filed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    valid_until TIMESTAMPTZ,
    recheck_requested_at TIMESTAMPTZ,
    superseded_by INT,
    attached_asset TEXT,
    archived_at TIMESTAMPTZ
)
"""

# Forever-rule migration for the live table (idempotent).
FILINGS_MIGRATION = [
    "ALTER TABLE successbrian_os.wf3_filings "
    "ALTER COLUMN valid_until DROP NOT NULL",
    "ALTER TABLE successbrian_os.wf3_filings "
    "ADD COLUMN IF NOT EXISTS attached_asset TEXT",
    "ALTER TABLE successbrian_os.wf3_filings "
    "ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ",
]

ALLM_DB = os.path.expanduser(
    "~/anything-llm/server/storage/anythingllm.db")


def _ensure_filings_schema(cur):
    cur.execute(FILINGS_DDL)
    for stmt in FILINGS_MIGRATION:
        cur.execute(stmt)


def _asset_slugs():
    """Workspace slugs that count as living published assets
    (Brian's generalized forever rule, 2026-10-28 16:25: a blog
    article, a website, a SaaS project, a video, a lead magnet —
    the marketing_asset class). Sourced from the allm_workspaces
    registry where it names them; the '-blog' suffix covers the
    blog fleet even where the registry lags."""
    slugs = set()
    for attr in ("BLOGS", "MARKETING_ASSETS"):
        obj = getattr(allm, attr, None)
        if isinstance(obj, dict):
            slugs.update(str(k) for k in obj.keys())
        elif isinstance(obj, (list, tuple, set)):
            for item in obj:
                if isinstance(item, dict):
                    v = item.get("slug") or item.get("workspace")
                    if v:
                        slugs.add(str(v))
                elif isinstance(item, str):
                    slugs.add(item)
    return slugs


def attached_asset_for(cap_id):
    """THE ATTACHMENT TEST (Brian, 2026-10-28; ticket #15):
    a capture is attached to a living published asset when its
    intel document (intel-capture-<id>.md) is embedded in one of
    that asset's workspaces. Returns the anchor workspace slug,
    or None. Price filings never take the exemption — prices
    are database state with their own recheck design."""
    try:
        db = sqlite3.connect(f"file:{ALLM_DB}?mode=ro",
                             uri=True)
        rows = db.execute(
            "SELECT w.slug FROM workspace_documents wd "
            "JOIN workspaces w ON w.id = wd.workspaceId "
            "WHERE wd.docpath LIKE ?",
            (f"%intel-capture-{int(cap_id)}.md%",)).fetchall()
        db.close()
    except Exception:
        return None
    assets = _asset_slugs()
    for (slug,) in rows:
        if slug and (slug.endswith("-blog") or slug in assets):
            return slug
    return None


def archive_superseded_attached(cur):
    """Used-but-superseded = ARCHIVED (Brian, 2026-10-28
    16:27): an attached filing that has been superseded is
    stamped archived_at — out of the active serving layer,
    still retrievable, NEVER deleted. Returns the count."""
    cur.execute(
        "UPDATE successbrian_os.wf3_filings SET "
        "archived_at = now() WHERE attached_asset IS NOT NULL "
        "AND superseded_by IS NOT NULL AND archived_at IS NULL")
    return cur.rowcount


# ------------------------------------------------------------------
# BLOG AWARENESS (WS3, Brian's upgrade order 2026-10-29 21:38 CDT:
# "build in the upgrades needed based on what we learned tonight").
# When a capture's text names a registered blog, the clerk attaches
# that blog's context — slug, derived launch state + next step,
# tier, open issue count — to the packet / WF3 filing AND to the
# clerk_sort record, and two word rules (reasons in words, never
# scores) adjust the sort:
#   (i)  a capture that resolves or advances an open item of a
#        Tier-1 (core-family) blog strengthens toward a WF1 board
#        packet, with the blog context attached;
#   (ii) a discovery about a HELD blog (an open
#        issue-skin-not-launchable Atlas task, or Tier-4 held in
#        the tier data) files as WF3 kept intel UNLESS its text
#        says the held state changed (skin launched / priced /
#        settled) — then it goes to the board.
# Borderline stays board, as always: a held-blog capture that does
# not declare itself a finished result is NOT forced into WF3.
#
# HOW THE CONTEXT IS OBTAINED (chosen route, and why): the blog
# list is read from campaignsdesk.blogs in the DB at runtime
# (never hardcoded), and state / next step / blockers come from
# IMPORTING campaignsdesk/code/blog_launch.py as a library
# (load_facts + derive_blog) — the one derivation Brian's launch
# state machine owns; the clerk does not reimplement it. If that
# import ever fails, the context degrades to slug/tier/blocker
# counts read from the same source tables blog_launch reads
# (blog_checklist + atlas.nodes issue tasks) with the state
# honestly marked unavailable — sorting never blocks on it.
#
# TIERS ARE DATA, NOT CODE: board/blog_tiers.json (source + date
# inside). Brian's future tier ruling edits that file only.
# CryptoStreemz / AegeanVedaFlow are HELD there: their tier
# placement is Brian's open question, they are NOT Tier 1.
BLOG_TIERS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "blog_tiers.json")
_BLOG_CACHE = {"at": 0.0, "contexts": None}

_HELD_CHANGE_PHRASES = (
    "skin launched", "skin is launched", "skin now live",
    "skin is now launchable", "skin priced", "skin is priced",
    "pricing set", "pricing settled", "composition settled",
    "skin composition settled", "no longer held", "held state changed",
    "skin is launchable",
)
_ADVANCE_PHRASES = (
    "resolves", "resolved", "resolving", "advances", "advanced",
    "completes", "completed", "settles", "settled", "now present",
    "recorded present", "is present", "shipped", "closes", "closed",
    "done for", "finished",
)


def load_blog_tiers():
    """Tier data from board/blog_tiers.json. Returns
    {slug: (tier_label, held_note_or_None)}; {} if unreadable."""
    try:
        data = json.load(open(BLOG_TIERS_PATH))
    except Exception:
        return {}
    out = {}
    for slug in data.get("tier1_core_family") or []:
        out[slug] = ("tier1", None)
    for slug in data.get("tier2") or []:
        out[slug] = ("tier2", None)
    for slug in data.get("tier3") or []:
        out[slug] = ("tier3", None)
    for slug in data.get("tier4_held") or []:
        out[slug] = ("tier4-held", "Tier 4 held in the tier data")
    for slug, note in (data.get("held") or {}).items():
        out[slug] = ("held", note)
    return out


def _blog_match_phrases(slug, name):
    """Normalized phrases that name this blog in capture text:
    the slug, the slug as words, the slug minus its -blog suffix,
    and the display name's core (parentheticals / working-name
    tails stripped). Longest phrases win at match time."""
    phrases = set()
    def add(p):
        p = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ",
                                       (p or "").lower())).strip()
        if len(p) >= 4:
            phrases.add(p)
    add(slug)
    add(slug.replace("-", " "))
    if slug.endswith("-blog"):
        add(slug[:-5])
        add(slug[:-5].replace("-", " "))
    core = re.sub(r"\([^)]*\)", " ", name or "")
    core = core.split("—")[0].split(" - ")[0]
    add(core)
    add(re.sub(r"\bblog\b", "", core))
    return sorted(phrases, key=len, reverse=True)


def load_blog_contexts(force=False):
    """{slug: context} for every registered blog, cached briefly.
    Context: slug, name, tier, held + held_reason, derived state,
    next step, open issue (blocker) list + count, checklist
    present/open item lists, source stamp, checked_at."""
    import time as _time
    now = _time.time()
    if (not force and _BLOG_CACHE["contexts"] is not None
            and now - _BLOG_CACHE["at"] < 300):
        return _BLOG_CACHE["contexts"]
    from datetime import datetime as _dt
    checked_at = _dt.now().astimezone().isoformat(timespec="seconds")
    tiers = load_blog_tiers()
    contexts = {}
    try:
        c = pm_core.conn()
        cur = c.cursor()
        cur.execute("SELECT slug, name FROM campaignsdesk.blogs "
                    "ORDER BY slug")
        blogs = cur.fetchall()
        c.close()
    except Exception:
        _BLOG_CACHE.update(at=now, contexts={})
        return {}
    # Primary: blog_launch.py's own derivation, imported.
    derived, derivation_source = {}, None
    try:
        sys.path.insert(0, os.path.expanduser("~/campaignsdesk/code"))
        import blog_launch as _bl
        conn = _bl.connect()
        try:
            facts = _bl.load_facts(conn)
        finally:
            conn.close()
        for slug, f in facts.items():
            derived[slug] = _bl.derive_blog(f)
        derivation_source = ("blog_launch.py load_facts()+derive_blog() "
                             "imported from ~/campaignsdesk/code "
                             "(checklist: campaignsdesk.blog_checklist; "
                             "blockers: atlas.nodes task:blog:<slug>:issue-*)")
    except Exception as exc:
        derivation_source = (f"blog_launch.py import unavailable "
                             f"({type(exc).__name__}: {exc}); state "
                             f"unavailable — counts read from "
                             f"campaignsdesk.blog_checklist + atlas.nodes")
        try:
            c = pm_core.conn()
            cur = c.cursor()
            cur.execute(
                "SELECT node_key FROM atlas.nodes WHERE node_key LIKE "
                "'task:blog:%:issue-%' AND status='queued'")
            blk = {}
            for (key,) in cur.fetchall():
                parts = key.split(":")
                if len(parts) >= 4:
                    blk.setdefault(parts[2], []).append(parts[3])
            c.close()
            for slug, _n in blogs:
                derived[slug] = {"state": "unknown (derivation "
                                 "unavailable)", "next_step": None,
                                 "blockers": sorted(blk.get(slug, [])),
                                 "checklist_present": [],
                                 "checklist_open": []}
        except Exception:
            pass
    for slug, name in blogs:
        d = derived.get(slug) or {}
        checklist_present, checklist_open = [], []
        steps = d.get("steps") or []
        for step, st in steps:
            if st == "done":
                checklist_present.append(step[0])
            elif st == "open":
                checklist_open.append(step[0])
        if not steps and "checklist_present" in d:
            checklist_present = d["checklist_present"]
        blockers = d.get("blockers") or []
        tier, tier_note = tiers.get(slug, ("not in tier data", None))
        held_reasons = []
        if "issue-skin-not-launchable" in blockers:
            held_reasons.append("open Atlas issue "
                                "issue-skin-not-launchable")
        if tier in ("held", "tier4-held"):
            held_reasons.append(tier_note or f"tier data says {tier}")
        nxt = d.get("next_step")
        contexts[slug] = {
            "slug": slug, "name": name,
            "tier": tier, "tier_note": tier_note,
            "held": bool(held_reasons),
            "held_reason": "; ".join(held_reasons) or None,
            "state": d.get("state"),
            "next_step": ({"key": nxt[0], "title": nxt[2]}
                          if nxt else None),
            "blockers": blockers,
            "open_issue_count": len(blockers),
            "checklist_present": checklist_present,
            "checklist_open": checklist_open,
            "source": derivation_source,
            "checked_at": checked_at,
            "_phrases": _blog_match_phrases(slug, name),
        }
    _BLOG_CACHE.update(at=now, contexts=contexts)
    return contexts


def match_blog(cap, contexts=None):
    """The registered blog a capture's text names, or None.
    Longest phrase match wins, so 'zilara blog' beats a bare
    'zilara' inside another blog's name."""
    text = " ".join([cap.get("title") or "", cap.get("context") or "",
                     cap.get("raw") or ""])
    norm = " " + re.sub(r"\s+", " ", re.sub(
        r"[^a-z0-9 ]", " ", text.lower())).strip() + " "
    contexts = contexts if contexts is not None else load_blog_contexts()
    best, best_len = None, 0
    for slug, ctx in contexts.items():
        for phrase in ctx.get("_phrases") or []:
            if len(phrase) > best_len and f" {phrase} " in norm:
                best, best_len = ctx, len(phrase)
    if best is None:
        return None
    return {k: v for k, v in best.items() if not k.startswith("_")}


def blog_context_line(ctx):
    """One plain line carrying a blog context, for packets/filings."""
    nxt = ctx.get("next_step")
    return (f"blog {ctx['slug']} ({ctx['name']}): tier {ctx['tier']}; "
            f"derived state {ctx.get('state')}; next step "
            f"{(nxt['key'] + ' — ' + nxt['title']) if nxt else 'none'}; "
            f"open issues {ctx['open_issue_count']}"
            + (f" ({', '.join(ctx['blockers'])})" if ctx["blockers"]
               else "")
            + (f"; HELD — {ctx['held_reason']}" if ctx["held"] else "")
            + f" [source: {ctx['source']}; checked {ctx['checked_at']}]")


_IMPROVEMENT_PHRASES = [
    "i want the ecosystem", "i want the system", "want the ecosystem to",
    "want the system to", "the ecosystem should", "ecosystem should",
    "ecosystem needs to", "the system should", "system needs to",
    "needs to tell me", "needs to tell brian", "tell me when",
    "should be able to", "i want the clerk", "want the clerk to",
    "can it be improved", "does it do what", "do it better",
]

_IMPROVEMENT_SUBJECTS = [
    ("dealsdesk", "DealsDesk"), ("campaignsdesk", "CampaignsDesk"),
    ("contactflowcrm", "ContactFlowCRM"),
    ("trafficstreemz", "TrafficStreemz"), ("clerk", "the clerk"),
    ("board", "the board"), ("altair", "Altair"), ("meghan", "Meghan"),
    ("successbrian os", "SuccessBrian OS"), ("hiro", "Hiro.fm"),
    ("ecosystem", "the ecosystem"),
]


def match_improvement_ask(cap):
    """Brian's improvement watch (2026-10-31): does this capture carry
    Brian asking for an ecosystem improvement? A word rule, answered in
    words — returns {phrases, subjects} or None. Detection only; the
    current-build and fitness answers are the package writer's job."""
    text = " ".join([cap.get("title") or "", cap.get("context") or "",
                     cap.get("raw") or ""]).lower()
    hits = [p for p in _IMPROVEMENT_PHRASES if p in text]
    if not hits:
        return None
    subjects = []
    for needle, label in _IMPROVEMENT_SUBJECTS:
        if needle in text and label not in subjects:
            subjects.append(label)
    return {"phrases": hits[:3], "subjects": subjects}


def classify(cap, contexts=None):
    """The clerk's sort, stated in words. Returns (route, reasons)
    where route is 'wf3' (keep: Workflow #3) or 'board' (Workflow
    #1 packet — the exit for everything the clerk doesn't keep;
    Workflow #2 receives kick-asides and WF1-check issues, as
    chartered)."""
    title = cap.get("title") or ""
    context = cap.get("context") or ""
    raw = cap.get("raw") or ""
    reasons = []
    declares = False
    if re.match(r"(?i)^INTEL\b", title) or re.match(
            r"(?i)^(VIDEO|PAGE|PRICE|WEB|RESEARCH)\s*:", title):
        declares = True
        reasons.append("arrives tagged as a filed result")
    if INTEL_MARKER in context:
        declares = True
        reasons.append("producer filed it as a lookup result")
    carries = False
    if len(raw) >= 400:
        carries = True
        reasons.append("carries a fleshed-out result body "
                       "(%d chars)" % len(raw))
    if "http://" in context or "https://" in context:
        carries = True
        reasons.append("carries its source (URL in context)")
    if declares and carries:
        route = "wf3"
    else:
        route = "board"
        if not declares:
            reasons.append("does not declare itself a result — "
                           "judgment is the default")
        if not carries:
            reasons.append("carries no worked result or source — "
                           "judgment is the default")
    # BLOG AWARENESS overlay (see the section above classify):
    # context is attached whenever a registered blog is named;
    # the two word rules below are the only routing effects.
    try:
        ctx = match_blog(cap, contexts=contexts)
    except Exception:
        ctx = None
    cap["_blog_context"] = ctx
    # IMPROVEMENT WATCH overlay (Brian 2026-10-31): flag captures where
    # Brian is asking for an ecosystem improvement, so the ask is never
    # filed as mere prose. Detection rides along; routing unchanged.
    try:
        imp = match_improvement_ask(cap)
    except Exception:
        imp = None
    cap["_improvement"] = imp
    if imp:
        reasons.append(
            "reads as Brian asking for an ecosystem improvement "
            f"('{imp['phrases'][0]}')"
            + (f" — subject: {', '.join(imp['subjects'])}"
               if imp["subjects"] else "")
            + " — improvement watch: current build + fitness owed")
    if ctx:
        reasons.append(
            "names a registered blog — blog context attached: "
            + blog_context_line(ctx))
        text_low = " ".join([title, context, raw]).lower()
        if ctx["held"]:
            changed = [p for p in _HELD_CHANGE_PHRASES
                       if p in text_low]
            if changed:
                reasons.append(
                    f"blog {ctx['slug']} is held ({ctx['held_reason']}) "
                    f"BUT the text says the held state changed "
                    f"('{changed[0]}') — that is a judgment for the "
                    f"board, not a filing: board packet")
                route = "board"
            elif route == "wf3":
                reasons.append(
                    f"blog {ctx['slug']} is held ({ctx['held_reason']}) "
                    f"and the text does not say the held state "
                    f"changed — a discovery about a held blog is "
                    f"kept intel: Workflow #3 filing, blog context "
                    f"attached")
            else:
                reasons.append(
                    f"blog {ctx['slug']} is held ({ctx['held_reason']}) "
                    f"and the text does not say the held state "
                    f"changed, but this capture does not declare "
                    f"itself a finished result — borderline stays "
                    f"with the board, blog context attached")
        elif ctx["tier"] == "tier1":
            advances = [p for p in _ADVANCE_PHRASES if p in text_low]
            if advances:
                reasons.append(
                    f"blog {ctx['slug']} is a Tier 1 core-family blog "
                    f"and the text says an open item is resolved or "
                    f"advanced ('{advances[0]}') — that strengthens "
                    f"it toward a Workflow #1 board packet, blog "
                    f"context attached")
                route = "board"
            else:
                reasons.append(
                    f"blog {ctx['slug']} is a Tier 1 core-family blog; "
                    f"the text does not say an open item is resolved "
                    f"or advanced — routing unchanged, blog context "
                    f"attached")
    # BODY PRICE overlay (capture #1138 follow-up, 2026-11-10):
    # a capture whose body carries a price pattern is price
    # intel even under a plain title — stated here so the sort
    # shows its reason; assess_shelf_life applies the kind.
    try:
        _bph = _body_price_hit(cap)
    except Exception:
        _bph = None
    if _bph:
        reasons.append(
            f"body carries a price pattern ({_bph[0]}: "
            f"'{_bph[1]}') — price intel by body scan")

    # AI-THINKING overlay (Brian, 2026-11-10): flag captures
    # that carry what businesses think about AI solving their
    # problems — the lens Brian reads by. Detection only;
    # routing unchanged.
    try:
        _ait = match_ai_thinking(cap)
    except Exception:
        _ait = None
    cap["_ai_thinking"] = _ait
    if _ait:
        reasons.append(
            "carries business AI thinking — " + _ait["reason"])

    # COMPETITIVE overlay (Brian, 2026-12-07): is this
    # competitive intelligence, and whose? Detection rides
    # along (cap['_competitive']); routing effects live in
    # file_wf3 (sbos scope files to the competitor body) and
    # in run()'s additive copy for board-routed captures.
    try:
        _comp = match_competitive(cap)
    except Exception:
        _comp = None
    cap["_competitive"] = _comp
    if _comp:
        reasons.append(_comp["reason"])

    # ARTICLE OVERLAY (Brian, 2026-11-01): for kept intel, the clerk also
    # asks the article question — is this related to an article we need on
    # a blog? Existing article FIRST, then new-article via blog boundaries
    # (board/article_match.py). A matcher failure must never break the
    # clerk, so this is best-effort and silent on error.
    if route == "wf3":
        try:
            import article_match as _am
            reasons.append(_am.assess(cap))
        except Exception:
            pass
    return route, reasons


def _checked_on(cap):
    """The date the intel was checked, parsed from its context
    ('checked 2026-10-20'); None when the filing doesn't say."""
    m = re.search(r"checked[^0-9]{0,12}(\d{4}-\d{2}-\d{2})",
                  cap.get("context") or "", re.I)
    if m:
        try:
            from datetime import date as _date
            y, mo, d = (int(x) for x in m.group(1).split("-"))
            return _date(y, mo, d)
        except Exception:
            return None
    return None


# BODY PRICE SCAN (2026-11-10; from the clerk filing-flow repair
# record, capture #1138): the title rule in assess_shelf_life
# missed an October AMD price that sat in the capture BODY under
# a plain title, so the capture was filed as a document instead
# of price state. The scan below extends the same word-rule
# style to the body: a currency amount counts as a price
# observation only when a price-context word stands next to
# it. Bare dollar mentions in prose (a budget figure, a total
# raised, a savings anecdote) do NOT hit — every pattern names
# the framing that makes the amount a price, and the hit text
# travels into the clerk's stated basis so the sort stays
# auditable. Words and reasons, no scores (Brian's clerk law).
# FIGURE GUARD (2026-12-02): even undeclared, some dollar
# amounts are figures, not prices, and must never mint price
# intel. Two named signals, checked on the text right after an
# amount: a SCALE word (B / bn / billion — no shelf item costs
# billions; M stays a price suffix on purpose, capture #1834) and,
# for titles, an AGGREGATE word within the next three words
# (sales, revenue, a deal, a contract — the amount is the size
# of a business event, not the price of a thing).
_FIGURE_SCALE_AFTER = re.compile(r"(?i)^\s*(?:b|bn|billion)\b")
_FIGURE_WORDS = {
    "sales", "revenue", "earnings", "profit", "profits", "loss",
    "losses", "deal", "contract", "funding", "valuation",
    "budget", "damages", "settlement", "fine", "fines",
}


def _after_is_figure(after, aggregate=False):
    if _FIGURE_SCALE_AFTER.match(after or ""):
        return True
    if aggregate:
        words = re.findall(r"[a-z]+", (after or "").lower())[:3]
        if any(w in _FIGURE_WORDS for w in words):
            return True
        if "market" in words and "cap" in words:
            return True
    return False


def _title_has_price_amount(title):
    """True when the title carries at least one dollar amount
    that is not a figure (the title '$' price rule, guarded)."""
    for m in re.finditer(
            r"\$([\d,]+(?:\.\d{1,2})?)([kKmM])?", title or ""):
        if not _after_is_figure(title[m.end():], aggregate=True):
            return True
    return False


def _declared_reference(cap):
    """The producer's FIGURES-NOT-PRICES declaration, read from
    the capture context (the provenance line the filing tool
    writes — never the body, so quoted text cannot spoof it).
    A PRICE: title is the producer's stronger declaration the
    other way and outranks the stamp."""
    if FIGURES_MARKER not in (cap.get("context") or ""):
        return False
    t = (cap.get("title") or "").lstrip()
    if re.match(r"(?i)^(INTEL\s*[—-]\s*)?PRICE\b", t):
        return False
    return True


_BODY_PRICE_PATTERNS = [
    ("amount after a price verb",
     re.compile(r"(?i)\b(?:costs?|priced(?:\s+at)?|lists?\s+at|"
                r"listed\s+at|sells?(?:\s+for)?|selling\s+for|"
                r"retail(?:s|ing)?(?:\s+at)?|goes\s+for|"
                r"in\s+stock\s+at|on\s+sale\s+(?:at|for)|"
                r"sticker(?:\s+price)?|msrp)\b"
                r"[^$.\n]{0,40}?\$([\d,]+(?:\.\d{1,2})?)")),
    ("price word next to an amount",
     re.compile(r"(?i)\bprices?\b[^$.\n]{0,40}?"
                r"\$([\d,]+(?:\.\d{1,2})?)")),
    ("amount next to a following price word",
     re.compile(r"(?i)\$([\d,]+(?:\.\d{1,2})?)[^$.\n]{0,40}?"
                r"\bprices?\b")),
    ("market verb at an amount",
     re.compile(r"(?i)\b(?:closed|closing|trading|trades|"
                r"settled|opened)\b[^$.\n]{0,24}?"
                r"\$([\d,]+(?:\.\d{1,2})?)")),
    ("amount per unit",
     re.compile(r"(?i)\$([\d,]+(?:\.\d{1,2})?)\s*(?:/|per)\s*"
                r"(?:gb|gib|tb|unit|month|mo|seat|user)\b")),
]


def _body_price_hit(cap):
    """First price pattern found in the capture BODY (its raw
    text), as (pattern_name, matched_text) — or None. The title
    is NOT scanned here: title markers are the older rule's
    job (assess_shelf_life checks those first)."""
    body = cap.get("raw") or ""
    if "$" not in body:
        return None
    for name, rx in _BODY_PRICE_PATTERNS:
        for m in rx.finditer(body):
            if _FIGURE_SCALE_AFTER.match(body[m.end(1):]):
                continue
            return name, " ".join(m.group(0).split())
    return None

# ------------------------------------------------------------------
# AI-THINKING LENS (Brian, 2026-11-10 00:54 CST: "what matters to
# BRIAN is learning more and more about AI and what businesses are
# thinking in regards to how AI solves their problems"; 00:57 CST:
# "program this logic into my flow into actual code"). A word
# rule in the clerk's style — named patterns, the reason stated
# in words, NO score: does this item carry what businesses and
# operators THINK about AI solving business problems — their
# results in their own words, adoption and pricing moves for
# business AI, vendor AI-for-business announcements with
# customer outcomes attached — as opposed to pure tech specs or
# model news? Detection rides along in classify()
# (cap["_ai_thinking"]); routing is unchanged. Stored tags live
# in successbrian_os.ai_thinking_tags (the backfill verb below);
# Brian's monthly positioning pulse reads them through
# tools/ecosystem_intel/ai_thinking_feed.py.
_AI_ANCHOR = (r"(?:\bai\b|\ba\.i\.\b|artificial intelligence"
              r"|\bai agents?\b|\bchatbots?\b|\bcopilot\b"
              r"|\bautomation\b)")
_AI_THINKING_PATTERNS = [
    ("operator outcome in their own words",
     re.compile(r"(?i)\b(?:we|our (?:team|business|company|shop|"
                r"store|agency|clients?|customers?))\b"
                r"[\s\S]{0,90}?" + _AI_ANCHOR +
                r"[\s\S]{0,90}?\b(?:sav\w+|cut|reduc\w+|increas\w+"
                r"|grew|grow\w+|book\w+|clos\w+|answer\w+|handl\w+"
                r"|respond\w+|free\w+|missed calls?)\b")),
    ("customers reporting AI results",
     re.compile(r"(?i)\b(?:customers?|clients?|businesses|"
                r"companies|operators?|owners?|firms?)\b"
                r"[^.\n]{0,70}?(?:using|use|used|adopt\w+|deploy\w+"
                r"|report\w*|achiev\w+|gain\w+|sav\w+|seeing|saw)"
                r"\b[^.\n]{0,70}?" + _AI_ANCHOR)),
    ("outcome-based AI offer",
     re.compile(r"(?i)(?:" + _AI_ANCHOR +
                r"[^.\n]{0,80}?\b(?:outcome[- ]based|tied to "
                r"(?:customer )?outcomes?|measurable (?:goals|"
                r"results|outcomes))\b"
                r"|\b(?:outcome[- ]based|tied to (?:customer )?"
                r"outcomes?|measurable (?:goals|results|outcomes))"
                r"\b[^.\n]{0,80}?" + _AI_ANCHOR + r")")),
    # The problem nouns stay CONCRETE service-business
    # functions: the first full backfill (2026-11-10) showed
    # the loose words (follow-ups, pipeline, dispatch,
    # booking) firing on the ecosystem's own machinery prose,
    # where they mean code, not a business problem.
    ("AI handed a business problem",
     re.compile(r"(?i)(?:" + _AI_ANCHOR +
                r"[^.\n]{0,70}?\b(?:lead management|lead "
                r"generation|self[- ]scheduling|appointments?|"
                r"support tickets?|customer "
                r"(?:support|service)|phone calls?|call handling)"
                r"\b"
                r"|\b(?:lead management|lead generation|"
                r"self[- ]scheduling|appointments?|"
                r"support tickets?|customer (?:support|service)|"
                r"phone calls?|call handling)\b[^.\n]{0,70}?"
                + _AI_ANCHOR + r")")),
    ("businesses adopting AI",
     re.compile(r"(?i)\b(?:businesses|companies|smbs?|small "
                r"businesses|enterprises?|operators?|owners?|"
                r"firms?)\b[^.\n]{0,70}?\b(?:adopt\w+|deploy\w+|"
                r"piloting|rolling out|paying for|spending on)\b"
                r"[^.\n]{0,70}?" + _AI_ANCHOR)),
    ("AI pricing move for business",
     re.compile(r"(?i)" + _AI_ANCHOR +
                r"[^.\n]{0,50}?\b(?:pricing|prices?|per[- ]seat|"
                r"per[- ]user|subscription|plans?)\b[^.\n]{0,50}?"
                r"\b(?:business|enterprise|teams?|smb|commercial|"
                r"customers?)\b")),
    ("survey of business AI thinking",
     re.compile(r"(?i)\b(?:survey|study|poll|benchmark|report)\b"
                r"[^.\n]{0,70}?\b(?:businesses|business owners|"
                r"operators|executives|leaders|smbs?)\b"
                r"[^.\n]{0,70}?" + _AI_ANCHOR)),
    ("share of businesses using AI",
     re.compile(r"(?i)\b\d{1,3}\s?%\b[^.\n]{0,50}?\b(?:of )?"
                r"(?:businesses|companies|owners|operators|smbs?|"
                r"respondents)\b[^.\n]{0,60}?" + _AI_ANCHOR)),
]

_AI_TAGGER_ID = "scatter_clerk.match_ai_thinking v1 (2026-11-10)"


def _ai_thinking_scan_text(cap):
    return " ".join([cap.get("title") or "",
                     cap.get("context") or "",
                     cap.get("raw") or cap.get("raw_text") or ""])


# A hit whose own matched words are code talking about itself
# (a self-test fixture, a unit test) is machinery, not a
# business thinking about AI — the fixture titled "... AI
# pipeline" in capture #1097 is the found example (2026-11-10
# backfill). The exclusion reads the matched span only.
_AI_THINKING_EXCLUSIONS = ("selftest", "self-test", "self test",
                           "fixture", "unit test", "py_compile")


def match_ai_thinking(cap):
    """Brian's AI-thinking lens: does this capture carry what
    businesses/operators think about AI solving business
    problems? A word rule, answered in words — returns
    {"patterns": [(name, matched), ...], "reason": str} or
    None. A pattern either hits or it doesn't; the reason
    names the pattern and quotes the words that hit. No
    score, no grading of worth."""
    text = _ai_thinking_scan_text(cap)
    if not text.strip():
        return None
    hits = []
    for name, rx in _AI_THINKING_PATTERNS:
        m = rx.search(text)
        if m:
            matched = " ".join(m.group(0).split())[:160]
            if any(x in matched.lower()
                   for x in _AI_THINKING_EXCLUSIONS):
                continue
            hits.append((name, matched))
        if len(hits) >= 3:
            break
    if not hits:
        return None
    reason = "; ".join(f"{name} ('{matched}')"
                       for name, matched in hits)
    return {"patterns": hits, "reason": reason}


def _ensure_ai_thinking_schema(cur):
    cur.execute(
        "CREATE TABLE IF NOT EXISTS "
        "successbrian_os.ai_thinking_tags ("
        " capture_id integer PRIMARY KEY,"
        " ai_thinking boolean NOT NULL,"
        " patterns text NOT NULL DEFAULT '',"
        " reason text NOT NULL DEFAULT '',"
        " tagger text NOT NULL,"
        " tagged_at timestamptz NOT NULL DEFAULT now())")


def ai_thinking_backfill(limit=200, dry_run=False):
    """Standalone backfill: run the AI-thinking lens over the
    most recent `limit` captures and store each verdict +
    reason in successbrian_os.ai_thinking_tags, where the
    monthly pulse reads it. Existing tags for a capture are
    refreshed in place. Prints the YES count and sample
    reasons; ends AI_THINKING_BACKFILL_OK."""
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(
        "SELECT id, title, coalesce(context,''), "
        "coalesce(raw_text,'') FROM atlas.scattered_captures "
        "ORDER BY id DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    if not dry_run:
        _ensure_ai_thinking_schema(cur)
    yes = []
    n_no = 0
    for r in rows:
        cap = {"id": r[0], "title": r[1], "context": r[2],
               "raw": r[3]}
        hit = match_ai_thinking(cap)
        if hit:
            yes.append((r[0], r[1], hit))
            patterns = ", ".join(n for n, _ in hit["patterns"])
            reason = hit["reason"]
        else:
            n_no += 1
            patterns = ""
            reason = "no business-AI-thinking pattern hit"
        if not dry_run:
            cur.execute(
                "INSERT INTO successbrian_os.ai_thinking_tags "
                "(capture_id, ai_thinking, patterns, reason, "
                "tagger) VALUES (%s, %s, %s, %s, %s) "
                "ON CONFLICT (capture_id) DO UPDATE SET "
                "ai_thinking=EXCLUDED.ai_thinking, "
                "patterns=EXCLUDED.patterns, "
                "reason=EXCLUDED.reason, tagger=EXCLUDED.tagger, "
                "tagged_at=now()",
                (r[0], bool(hit), patterns, reason,
                 _AI_TAGGER_ID))
    if not dry_run:
        c.commit()
    c.close()
    print(f"AI-THINKING BACKFILL: scanned {len(rows)} captures, "
          f"{len(yes)} tagged ai-thinking, {n_no} not"
          + (" (dry run — nothing stored)" if dry_run else ""))
    for cid, title, hit in yes[:5]:
        print(f"  YES #{cid}: {title}")
        print(f"    reason: {hit['reason']}")
    print("AI_THINKING_BACKFILL_OK")
    return 0


def ai_thinking_selftest():
    """AI-thinking lens test path (Brian's lens, 2026-11-10):
    IN-MEMORY sample captures through match_ai_thinking() and
    classify(). Nothing is filed or written. The ASCENT-style
    announcement and the operator case study must tag YES with
    their pattern named; the GPU spec sheet and the model
    release must tag NO. Prints AI_THINKING_SELFTEST_OK when
    all pass."""
    samples = [
        ("ascent-style-vendor-announcement", {
            "id": None,
            "title": "INTEL — Aptean launches ASCENT, an "
                     "outcome-based AI partnership",
            "context": ("checked 2026-10-07; source "
                        "https://example.invalid/ascent"),
            "raw": ("Aptean announced ASCENT at UNITE: baselines "
                    "agreed up front, measurable goals on a "
                    "30/60/90 cadence, and part of Aptean's own "
                    "economics tied to customer outcomes. The "
                    "first agents cover lead management and "
                    "self-scheduling for home-services customers, "
                    "with results reviewed against the agreed "
                    "baselines every month."),
        }, True, "outcome-based AI offer"),
        ("operator-case-study-with-numbers", {
            "id": None,
            "title": "How one 40-person home-services shop "
                     "stopped missing calls",
            "context": "",
            "raw": ("We run a 40-person home-services company "
                    "out of Minneapolis. Last spring we put an "
                    "AI agent on the phones after hours. It "
                    "answers every call, books the appointment, "
                    "and texts the customer a confirmation. We "
                    "cut missed calls to near zero and booked "
                    "jobs went up 23% in the first quarter — "
                    "the crew starts every morning with a full "
                    "board."),
        }, True, "operator outcome in their own words"),
        ("survey-adoption-numbers", {
            "id": None,
            "title": "Survey: small businesses lean into AI "
                     "for support",
            "context": "",
            "raw": ("A new survey of 1,200 small businesses "
                    "finds 61% of respondents use AI for "
                    "customer support this year, up from 44% "
                    "last year, and most owners say the tools "
                    "answer routine questions overnight while "
                    "the office is closed."),
        }, True, "survey of business AI thinking"),
        ("gpu-spec-sheet", {
            "id": None,
            "title": "PRICE: Tesla V100 32GB PCIe — $899.95",
            "context": "checked 2026-11-09; server store listing",
            "raw": ("Listing check: Tesla V100 32GB, HBM2 "
                    "memory, 5,120 CUDA cores, 250W TDP, PCIe "
                    "form factor. Works out to $28.12/GB at "
                    "this week's ask, unchanged from the prior "
                    "reading. Two units in stock at the store."),
        }, False, None),
        ("model-release-note", {
            "id": None,
            "title": "New open-weights model: 128k context, "
                     "benchmark highs",
            "context": "",
            "raw": ("The lab released its newest open-weights "
                    "model this morning: 70B parameters, a 128k "
                    "token context window, and top scores on "
                    "the standard reasoning benchmarks. Weights "
                    "are on the hub under an Apache license; "
                    "inference providers list it at $0.40 per "
                    "million tokens."),
        }, False, None),
        ("code-fixture-control", {
            "id": None,
            "title": "P40 flip logic KILLED in dormant scripts",
            "context": "",
            "raw": ("Cleanup complete: the flip logic is gone "
                    "from the dormant scripts, including a "
                    "pipeline self-test fixture titled 'Dual "
                    "Tesla P40 48GB VRAM AI for LLM Inference "
                    "Price History' in the valuation selftest."),
        }, False, None),
        ("internal-machinery-control", {
            "id": None,
            "title": "Podcast handoff #1340 returned a memo, "
                     "not a script",
            "context": "",
            "raw": ("The Friday 19:00 kickoff ran, the handoff "
                    "queue drained, but the writing step "
                    "returned a findings memo instead of a "
                    "dialogue script, so no MP3 was produced. "
                    "The ten podcast tasks remain pending."),
        }, False, None),
    ]
    failures = 0
    for label, cap, expected_yes, expected_pattern in samples:
        hit = match_ai_thinking(cap)
        got_yes = hit is not None
        ok = got_yes == expected_yes
        if expected_pattern:
            ok = ok and expected_pattern in hit["reason"]
        failures += 0 if ok else 1
        print(f"SAMPLE {label}: ai_thinking={got_yes} "
              f"(expected {expected_yes}) "
              f"{'PASS' if ok else 'FAIL'}")
        print(f"  reason: {hit['reason'] if hit else 'no hit'}")
    probe = dict(samples[1][1])
    _route, reasons = classify(probe)
    has = any("business AI thinking" in r for r in reasons)
    failures += 0 if has else 1
    print(f"  classify ai-thinking reason: {has} (expected True) "
          f"{'PASS' if has else 'FAIL'}")
    probe2 = dict(samples[3][1])
    _route2, reasons2 = classify(probe2)
    has2 = any("business AI thinking" in r for r in reasons2)
    failures += 0 if not has2 else 1
    print(f"  classify ai-thinking reason (gpu): {has2} "
          f"(expected False) {'PASS' if not has2 else 'FAIL'}")
    print("AI_THINKING_SELFTEST_" + ("FAILED" if failures
                                     else "OK"))
    return 1 if failures else 0





# ------------------------------------------------------------------
# COMPETITIVE-INTEL OVERLAY (Brian, 2026-12-07 22:09 CST:
# "competitive intelligence needs to be wired to the clerk
# ingestion system. incoming intelligence should be checked to
# see if it's related to competitive intelligence; and then
# questions asked to find out what else we need to know").
#
# The check is a word rule in the clerk's own style: it names
# the ruled SBOS competitors it hit and states its reason in
# words. Detection rides along in classify(); the routing
# effect lives in file_wf3 / file_competitive_copy.
#
# SCOPE DISCIPLINE: this check is for SuccessBrian OS PRODUCT
# competitors only. Competitive material for another product
# or domain — ContactFlowCRM's field, a blog's niche
# competitor scan, coaches'/influencers' promotions — keeps
# its existing home; the check says so in its reason and does
# not reroute it.
#
# ROUTING: a capture scoped 'sbos' files into the dedicated
# competitor body (COMPETITIVE_WORKSPACE, Brian's ruling
# 2026-12-07 21:38) — in file_wf3 as its WF3 home, and for
# board-routed captures as an ADDITIVE copy (the packet route
# is untouched). On a kept competitive filing the clerk also
# asks what else we need to know: the capture is checked
# against COMPETITOR_PROFILE_CHECKLIST and one question per
# uncovered area is filed to successbrian_os.pending_questions
# — the question machinery clerk_tray / clerk_disposition
# already use (asked_by below; deduped one open question per
# competitor + area by a marker in the context). These are
# SYSTEM research questions, worked by the system's
# researchers — never a direct send to Brian, never external.
COMPETITIVE_WORKSPACE = "successbrian-os-competitive-research"
COMPETITIVE_QUESTION_ASKER = "scatter-clerk-competitive"

# THE RULED COMPETITOR LIST — one home. When Brian rules a
# product a SuccessBrian OS competitor, its row lands HERE
# (display name, aliases the check matches on, the ruling)
# and nowhere else in the clerk.
SBOS_COMPETITORS = [
    {"slug": "myco", "name": "MyCo by HoneyBook",
     "aliases": ("myco", "honeybook"),
     "ruled": "Brian, 2026-12-07: direct competitor"},
    {"slug": "paperclip", "name": "Paperclip OS",
     "aliases": ("paperclip",),
     "ruled": "Brian, 2026-10-24: competitor"},
    {"slug": "viktor", "name": "Viktor",
     "aliases": ("viktor",),
     "ruled": "Brian, 2026-11-13: direct competitor"},
    {"slug": "lindy", "name": "Lindy",
     "aliases": ("lindy",),
     "ruled": "comparison slate, 2026-10-29: nearest-rival class"},
]

# Competitor-class words: competitive framing that, WITH a
# SuccessBrian OS reference, marks a capture as SBOS
# competitive intel even when no specific rival is named yet.
_COMPETITOR_CLASS_PHRASES = (
    "competitor", "competing product", "rival",
    "alternative to", "head-to-head", "head to head",
    "vs successbrian", "successbrian os vs",
    "competitive product", "direct competitor",
    "competitive analysis", "competitive intelligence",
    "competitor analysis",
)
_SBOS_FRAMING_PHRASES = ("successbrian", "sbos")

# Other-domain competitive material: competitive, but NOT
# SBOS's. (needles, label, existing home) — the first hit
# names the distinction in the check's reason.
_OTHER_DOMAIN_COMPETITIVE = [
    (("contactflowcrm", "contactflow crm", "thesaga",
      "the saga app", "saga deep profile"),
     "ContactFlowCRM's competitive field",
     "the ContactFlowCRM competitive-landscape home"),
    (("competitor scan", "readership analysis"),
     "a blog's niche competitor scan",
     "the blog's own planning home (competitor scan + "
     "readership analysis are standard blog-planning items)"),
    (("influencer", "coaches", "coach's", "coaches'"),
     "coaches'/influencers' promotions intel",
     "ai-strategies-competitive-research"),
]

# THE COMPETITOR-PROFILE CHECKLIST — one home. The seven
# areas of Spencer's MyCo question set (2026-12-07), with the
# economics area probed twice (tiers, then per-action burn —
# the burn is the half vendors never publish). 'cover' is the
# word rule for "this capture already carries this area": any
# hit means covered. An uncovered area is a statement about
# the CAPTURE's text, never about the world — not knowing is
# not the same as not.
COMPETITOR_PROFILE_CHECKLIST = [
    {"area": "source-honesty",
     "label": "source honesty — verified fact vs vendor "
              "claim vs invented",
     "cover": ("verified", "not documented", "vendor claim",
               "self-reported", "checked against", "graded"),
     "question": "{name}: what is actually documented about "
                 "how {name} works under the hood — and which "
                 "claims about it are verified fact, which are "
                 "the vendor's own claims, and which are "
                 "unverified?"},
    {"area": "pricing-tiers",
     "label": "pricing — tiers and what each includes",
     "cover": ("pricing", "per month", "/mo", "tier", "$"),
     "question": "{name}: what are the current pricing tiers, "
                 "what does each include, and when were they "
                 "last checked against the vendor's own "
                 "pricing page?"},
    {"area": "per-action-burn",
     "label": "unit economics — per-action cost / credit burn",
     "cover": ("per-action", "per action", "burn",
               "cost per", "credits per", "credit cost"),
     "question": "{name}: per-action economics — what does "
                 "one unit of work (a morning brief, a drafted "
                 "reply, an invoice chase, or its equivalent) "
                 "cost in credits or dollars, and how far does "
                 "the mid tier actually stretch for a solo "
                 "operator?"},
    {"area": "limits",
     "label": "limits — what it cannot do; multi-business; "
              "export; self-hosted",
     "cover": ("self-hosted", "self hosted", "data export",
               "export their data", "multiple businesses",
               "multi-business", "cannot do", "can not do",
               "no self-host"),
     "question": "{name}: what are the limits — what can it "
                 "not do, can one owner run multiple "
                 "businesses on it, can the owner export "
                 "their data and leave, and is there any "
                 "self-hosted or local option?"},
    {"area": "special-programs",
     "label": "special programs — done-with-you / "
              "implementation offers",
     "cover": ("myco edge", "program", "done-with-you",
               "done with you", "implementation",
               "dedicated ai engineer", "design-partner",
               "design partner"),
     "question": "{name}: does it run a special program (a "
                 "done-with-you build, a dedicated engineer, "
                 "a design-partner offer)? Who qualifies, how "
                 "many spots, what does the customer keep when "
                 "it ends, and what does it convert into?"},
    {"area": "approval-control",
     "label": "approval / autonomy control — granularity "
              "and urgency triage",
     "cover": ("approval", "approve", "auto-send",
               "auto send", "without asking", "quiet hours",
               "urgency", "threshold"),
     "question": "{name}: how granular is the approval "
                 "control — can the owner set standing rules "
                 "or thresholds (auto-send under a limit, "
                 "auto-follow-up after N days, hold invoices "
                 "for review), and how does it decide what is "
                 "urgent at night or on weekends?"},
    {"area": "positioning",
     "label": "positioning — who it is for; who it is "
              "taking customers from",
     "cover": ("positioning", "audience", "who it's for",
               "who it is for", "taking customers",
               "solo operator", "non-technical",
               "target market"),
     "question": "{name}: who is it for, exactly — and who "
                 "is it taking customers from: users of other "
                 "named tools, generic AI assistants, or "
                 "people who had no system at all?"},
    {"area": "others-saying",
     "label": "what others are saying — independent reviews, "
              "complaints, retention",
     "cover": ("review", "complaint", "trustpilot",
               "capterra", "retention", "churn",
               "others are saying", "reddit"),
     "question": "{name}: what are others saying — "
                 "independent reviews and complaints (not "
                 "the vendor's own testimonials), and is "
                 "there any retention or churn evidence?"},
]


def match_competitive(cap):
    """The competitive-intel check (Brian, 2026-12-07): is
    this capture competitive intelligence, and if so, whose?
    A word rule, answered in words — returns a dict with
    'scope' ('sbos' | 'other' | 'unscoped'), the ruled
    competitors named, and a 'reason' that states the hits —
    or None when nothing competitive hits at all. Detection
    only; routing lives in file_wf3 / file_competitive_copy.
    """
    text = _ai_thinking_scan_text(cap).lower()
    if not text.strip():
        return None
    named = []
    for comp in SBOS_COMPETITORS:
        for alias in comp["aliases"]:
            if re.search(r"\b" + re.escape(alias) + r"\b",
                         text):
                named.append(comp)
                break
    class_hits = [p for p in _COMPETITOR_CLASS_PHRASES
                  if p in text]
    if not named and not class_hits:
        return None
    sbos = any(p in text for p in _SBOS_FRAMING_PHRASES)
    other = None
    for needles, label, home in _OTHER_DOMAIN_COMPETITIVE:
        hits = [n for n in needles if n in text]
        if hits:
            other = {"label": label, "home": home, "hits": hits}
            break
    named_bit = ""
    if named:
        named_bit = "names ruled SBOS competitor " + ", ".join(
            f"{c['name']} ('{c['aliases'][0]}' — {c['ruled']})"
            for c in named)
    class_bit = ""
    if class_hits:
        class_bit = ("competitive framing ("
                     + ", ".join(f"'{h}'" for h in class_hits[:3])
                     + ")")
    if named and (sbos or not other):
        scope = "sbos"
        reason = ("competitive-intel check: " + named_bit
                  + ("; " + class_bit if class_bit else "")
                  + f" — SuccessBrian OS competitive intel: "
                    f"files to {COMPETITIVE_WORKSPACE}")
    elif not named and class_hits and sbos and not other:
        scope = "sbos"
        reason = ("competitive-intel check: " + class_bit
                  + " tied to SuccessBrian OS, no rival named "
                    "yet — SuccessBrian OS competitive intel: "
                    f"files to {COMPETITIVE_WORKSPACE}")
    elif other:
        scope = "other"
        reason = ("competitive-intel check: competitive "
                  f"material, but for {other['label']} "
                  f"('{other['hits'][0]}') — NOT SuccessBrian "
                  f"OS product intel; keeps its existing home "
                  f"({other['home']}); SBOS competitive routing "
                  "does not apply"
                  + (f"; also present: {named_bit or class_bit}"
                     if (named or class_bit) else ""))
    else:
        scope = "unscoped"
        reason = ("competitive-intel check: "
                  + (named_bit or class_bit)
                  + " with no SuccessBrian OS reference and no "
                    "other domain named — noted, not routed "
                    "as SBOS competitive intel")
    return {"scope": scope, "competitors": named,
            "class_hits": class_hits, "other_domain": other,
            "reason": reason}


def competitive_gaps(cap, match):
    """What else do we need to know? The capture checked
    against COMPETITOR_PROFILE_CHECKLIST: one gap per area
    whose cover phrases the capture's text does not carry.
    Pure — no writes. Only 'sbos'-scoped matches ask."""
    if not match or match.get("scope") != "sbos":
        return []
    text = _ai_thinking_scan_text(cap).lower()
    if match.get("competitors"):
        name = match["competitors"][0]["name"]
    else:
        name = (f"the competitor in capture #{cap.get('id')}"
                if cap.get("id") else "this competitor")
    gaps = []
    for item in COMPETITOR_PROFILE_CHECKLIST:
        if any(n in text for n in item["cover"]):
            continue
        gaps.append({"area": item["area"], "label": item["label"],
                     "question": item["question"].format(
                         name=name)})
    return gaps


def file_competitive_questions(cap, match, dry_run=False):
    """File the gap questions through the existing question
    machinery (successbrian_os.pending_questions — the queue
    clerk_tray and clerk_disposition already file into).
    Deduped: one OPEN question per competitor + area, ever,
    by a marker in the context. These are system research
    questions: nothing is sent to Brian or anywhere external.
    Returns [{area, outcome, qid}] — outcome is 'filed',
    'already-open', or 'dry-run'."""
    gaps = competitive_gaps(cap, match)
    if not gaps:
        return []
    comp_slug = (match["competitors"][0]["slug"]
                 if match.get("competitors") else "unnamed")
    out = []
    c = None
    cur = None
    if not dry_run:
        c = pm_core.conn()
        cur = c.cursor()
    for g in gaps:
        marker = (f"[competitive-intel: {comp_slug}:{g['area']}]")
        if dry_run:
            print(f"[dry-run] would file competitive gap "
                  f"question {marker}: {g['question']}")
            out.append({"area": g["area"], "outcome": "dry-run",
                        "qid": None})
            continue
        cur.execute(
            "SELECT id FROM successbrian_os.pending_questions "
            "WHERE status = 'open' AND context LIKE %s",
            ("%" + marker + "%",))
        row = cur.fetchone()
        if row:
            out.append({"area": g["area"],
                        "outcome": "already-open", "qid": row[0]})
            continue
        context = (
            marker + f"\nSystem research question filed by the "
            f"scatter clerk's competitive-intel wiring (Brian, "
            f"2026-12-07) from Intel Bridge capture "
            f"#{cap.get('id')} ('{(cap.get('title') or '')[:200]}'), "
            f"kept in {COMPETITIVE_WORKSPACE}.\n"
            "This is a SYSTEM question: research it from "
            "primary sources and file the answer as a new "
            "Intel Bridge capture. It is not a ruling ask for "
            "Brian, and nothing is sent anywhere.")
        notes = (
            f"Competitor-profile checklist area '{g['area']}' "
            f"({g['label']}) is not covered by capture "
            f"#{cap.get('id')}. Coverage is the clerk's "
            "deterministic word rule over "
            "COMPETITOR_PROFILE_CHECKLIST in scatter_clerk.py "
            "— an uncovered area means the capture's text "
            "does not carry the area's cover phrases, not "
            "that the answer does not exist.")
        cur.execute(
            "INSERT INTO successbrian_os.pending_questions "
            "(asked_by, question, context, research_notes, "
            "priority) VALUES (%s, %s, %s, %s, 3) RETURNING id",
            (COMPETITIVE_QUESTION_ASKER, g["question"],
             context, notes))
        qid = cur.fetchone()[0]
        c.commit()
        out.append({"area": g["area"], "outcome": "filed",
                    "qid": qid})
    if c is not None:
        c.close()
    return out


def file_competitive_copy(cap, dry_run=False):
    """ADDITIVE competitive filing for a board-routed
    capture: a copy of the intel lands in the competitor
    body; the capture's primary route (its board packet) is
    untouched — no status change, no wf3 mark. Mirrors
    file_wf3's embed path. Returns {id, outcome, detail}."""
    match = cap.get("_competitive")
    if match is None:
        try:
            match = match_competitive(cap)
        except Exception:
            match = None
        cap["_competitive"] = match
    if not match or match.get("scope") != "sbos":
        return {"id": cap.get("id"), "outcome": "skipped",
                "detail": "not SBOS competitive intel"}
    kind, days, basis = assess_shelf_life(cap)
    if kind == "price":
        kind, days = "reference", SHELF_LIFE_DAYS["reference"]
        basis = ("reference intel is valuable for "
                 f"{days} days (operating default); additive "
                 "competitive copy of a board-routed capture")
    checked = _checked_on(cap)
    from datetime import date as _date, datetime as _dt, \
        timedelta as _td
    base = checked or _date.today()
    valid_until = _dt(base.year, base.month, base.day) \
        + _td(days=days)
    live = allm.live_workspaces()
    if COMPETITIVE_WORKSPACE not in live:
        return {"id": cap["id"], "outcome": "skipped",
                "detail": (f"workspace '{COMPETITIVE_WORKSPACE}' "
                           "not created in AnythingLLM yet")}
    text = (f"# {cap['title']}\n\n"
            f"Intel Bridge capture #{cap['id']}, additive "
            f"competitive copy filed by the scatter clerk "
            f"(Brian, 2026-12-07) — this capture's primary "
            f"route is its board packet; the copy is kept "
            f"here because the competitive-intel check scoped "
            f"it to SuccessBrian OS.\n"
            f"Clerk routing: competitive-intel rule — "
            f"{match['reason']}\n"
            f"Clerk assessment (the only one it makes): "
            f"{basis}. Checked "
            f"{checked.isoformat() if checked else 'date not stated'}; "
            f"valuable until {valid_until.date().isoformat()} — "
            f"recheck after that date.\n\n"
            f"## Context\n{cap['context'] or ''}\n\n"
            f"## Intel\n{cap['raw'] or ''}\n")
    filename = f"intel-capture-{cap['id']}.md"
    try:
        import kindex as _kx
        _cid = _kx.mint_id(f"intel-capture-{cap['id']}")
        text += (f"\nCanonical ID: {_cid} (master index: "
                 f"PostgreSQL successbrian_os.knowledge_index)\n")
    except Exception:
        pass
    if dry_run:
        print(f"[dry-run] would additively file competitive "
              f"copy of capture #{cap['id']} -> "
              f"{COMPETITIVE_WORKSPACE}/{filename}")
        file_competitive_questions(cap, match, dry_run=True)
        return {"id": cap["id"], "outcome": "kept",
                "detail": "dry-run"}
    try:
        loc = allm_embed.embed_latest(COMPETITIVE_WORKSPACE,
                                      filename, text)
    except Exception as e:
        return {"id": cap["id"], "outcome": "failed",
                "detail": (f"embed into "
                           f"'{COMPETITIVE_WORKSPACE}' failed: "
                           f"{type(e).__name__}: {e}")}
    _kindex_register(cap, "competitive",
                     slug=COMPETITIVE_WORKSPACE,
                     filename=filename, doc_text=text)
    _record_filing(cap["id"], COMPETITIVE_WORKSPACE, filename,
                   "competitive", checked, valid_until)
    qs = file_competitive_questions(cap, match, dry_run=False)
    return {"id": cap["id"], "outcome": "kept", "detail": loc,
            "competitive_questions": qs}


def competitive_selftest():
    """Competitive-intel wiring test path (Brian, 2026-12-07):
    IN-MEMORY sample captures through match_competitive(),
    competitive_gaps(), file_competitive_questions(dry) and
    classify(). Nothing is filed or written. The MyCo sample
    (tiers covered, burn + others-saying missing) must scope
    'sbos' and ask exactly those two questions; the bare
    Paperclip sample must ask all eight; the ContactFlowCRM
    and blog-scan samples must scope 'other' and ask nothing;
    the GPU sample must not hit at all. Prints
    COMPETITIVE_SELFTEST_OK when all pass."""
    samples = [
        ("myco-tiers-no-burn", {
            "id": None,
            "title": "INTEL — MyCo by HoneyBook pricing checked",
            "context": ("checked 2026-12-07 against the "
                        "vendor's own pricing page; verified"),
            "raw": ("MyCo by HoneyBook is a direct competitor "
                    "to SuccessBrian OS. Verified pricing: "
                    "Starter is $19 per month for 5,000 "
                    "credits, Pro $49, Ultra $99, tiers checked "
                    "against myco.com. Nothing sends without "
                    "owner approval — every draft waits for "
                    "the owner to approve. There is no "
                    "self-hosted option; it is cloud SaaS "
                    "only. It runs a program, MyCo Edge, with "
                    "a dedicated AI engineer doing an "
                    "implementation build with the owner. Its "
                    "audience is the solo operator who runs a "
                    "service business out of their inbox."),
        }, "sbos", ["per-action-burn", "others-saying"]),
        ("paperclip-bare", {
            "id": None,
            "title": "Paperclip OS launches a hosted plan",
            "context": "",
            "raw": "Paperclip announced a hosted plan today.",
        }, "sbos", [i["area"] for i in
                     COMPETITOR_PROFILE_CHECKLIST]),
        ("contactflowcrm-saga", {
            "id": None,
            "title": "ContactFlowCRM competitive landscape: "
                     "SAGA deep profile, field map, moat audit",
            "context": "",
            "raw": ("Saga is a competitor in the CRM field "
                    "for network marketers; its pricing tiers "
                    "are compared against ContactFlowCRM."),
        }, "other", []),
        ("blog-competitor-scan", {
            "id": None,
            "title": "AOEM blog planning package: competitor "
                     "scan + readership analysis filed",
            "context": "",
            "raw": ("The competitor scan for the blog's "
                    "niche is filed with its readership "
                    "analysis."),
        }, "other", []),
        ("gpu-control", {
            "id": None,
            "title": "PRICE: Tesla V100 32GB PCIe — $899.95",
            "context": "checked 2026-12-07; server store",
            "raw": ("Listing check: Tesla V100 32GB, HBM2 "
                    "memory, 5,120 CUDA cores, 250W TDP."),
        }, None, []),
        ("unnamed-rival-sbos", {
            "id": None,
            "title": "A new rival for SuccessBrian OS appears",
            "context": "",
            "raw": ("An unnamed competing product for solo "
                    "owners launched today."),
        }, "sbos", None),
    ]
    failures = 0
    for label, cap, expected_scope, expected_gaps in samples:
        m = match_competitive(cap)
        got_scope = m["scope"] if m else None
        ok = got_scope == expected_scope
        gaps = competitive_gaps(cap, m) if m else []
        gap_areas = [g["area"] for g in gaps]
        if expected_gaps is not None:
            ok = ok and gap_areas == expected_gaps
        failures += 0 if ok else 1
        print(f"SAMPLE {label}: scope={got_scope} "
              f"(expected {expected_scope}) "
              f"gaps={gap_areas} "
              f"{'PASS' if ok else 'FAIL'}")
        print(f"  reason: {m['reason'] if m else 'no hit'}")
        if m and expected_scope == "other":
            qs = file_competitive_questions(cap, m,
                                            dry_run=True)
            ok2 = qs == []
            failures += 0 if ok2 else 1
            print(f"  other-domain files no questions: {ok2} "
                  f"{'PASS' if ok2 else 'FAIL'}")
    probe = dict(samples[0][1])
    _route, reasons = classify(probe)
    has = any("competitive-intel check" in r for r in reasons)
    inroute = (probe.get("_competitive") or {}).get(
        "scope") == "sbos"
    ok3 = has and inroute
    failures += 0 if ok3 else 1
    print(f"  classify competitive reason: {has}; "
          f"_competitive scope sbos: {inroute} "
          f"{'PASS' if ok3 else 'FAIL'}")
    qs = file_competitive_questions(
        samples[0][1], match_competitive(samples[0][1]),
        dry_run=True)
    ok4 = [q["area"] for q in qs] == ["per-action-burn",
                                      "others-saying"]
    failures += 0 if ok4 else 1
    print(f"  dry-run question set (myco sample): "
          f"{[q['area'] for q in qs]} "
          f"{'PASS' if ok4 else 'FAIL'}")
    print("COMPETITIVE_SELFTEST_" + ("FAILED" if failures
                                     else "OK"))
    return 1 if failures else 0


def assess_shelf_life(cap):
    """THE clerk's one assessment: how long this intel stays
    valuable. Returns (kind, days, basis_text). Validity runs
    from the checked date when the filing states one, else from
    the filing date."""
    title = cap.get("title") or ""
    if (re.match(r"(?i)^(INTEL\s*[—-]\s*)?PRICE\b", title) \
            or re.search(r"(?i)\bprice\b", title) \
            or _title_has_price_amount(title)) \
            and not _declared_reference(cap):
        kind = "price"
    elif re.match(r"(?i)^(INTEL\s*[—-]\s*)?VIDEO\b", title):
        kind = "video"
    elif re.match(r"(?i)^(INTEL\s*[—-]\s*)?(PAGE|WEB)\b", title):
        kind = "page"
    else:
        kind = "reference"
    body_hit = None
    if kind == "reference":
        # Body-scan fallback (see _BODY_PRICE_PATTERNS above):
        # a would-be reference filing whose body carries a
        # real price pattern is price intel, and the basis
        # below names the pattern that hit. Producer-tagged
        # titles (price/video/page) never reach this branch —
        # their declared kind stands.
        body_hit = (None if _declared_reference(cap)
                    else _body_price_hit(cap))
        if body_hit:
            kind = "price"
    days = SHELF_LIFE_DAYS[kind]
    basis = (f"{kind} intel is valuable for {days} days "
             f"(operating default)")
    if body_hit:
        basis += (f"; price found in the capture body, not "
                  f"the title — {body_hit[0]}: "
                  f"'{body_hit[1]}'")
    if _declared_reference(cap) and kind == "reference":
        basis = ("producer-declared reference intel "
                 "(FIGURES-NOT-PRICES): dollar amounts are "
                 "reported figures, not price observations "
                 "— the price scan does not run on a "
                 "declared filing; " + basis)
    return kind, days, basis

EASY_QUESTIONS = [
    "Is this connected to a standing goal or launch — which one?",
    "Is this new, or a repeat of something the ecosystem already holds?",
    "What is the smallest next step that would move it?",
    "What breaks, rots, or is lost if this waits a month?",
    "What single piece of research would settle whether it matters?",
    "Does this need Brian himself, or can the ecosystem carry it?",
    "If it works, what does it feed — a desk, a launch, the fleet, the graph?",
]

STOP = set("the a an and or of to for in on with is are it its this "
           "that from by at as be was were will would can could".split())


def words(title):
    return {w for w in re.findall(r"[a-z0-9]+", title.lower())
            if w not in STOP and len(w) > 2}


def group(captures):
    """Group by the SSB's own cluster_key (set at capture time);
    title-word overlap is the fallback for unclustered captures."""
    by_cluster = {}
    loose = []
    for cap in captures:
        if cap.get("cluster"):
            by_cluster.setdefault(cap["cluster"], []).append(cap)
        else:
            loose.append(cap)
    groups = list(by_cluster.values())
    for cap in loose:
        ws = words(cap["title"])
        placed = False
        for g in groups:
            gw = words(g[0]["title"])
            union = ws | gw
            sim = len(ws & gw) / len(union) if union else 0
            if sim >= 0.45:
                g.append(cap)
                placed = True
                break
        if not placed:
            groups.append([cap])
    return groups


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"last_capture_id": 0}


def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(s, open(STATE, "w"), indent=1)


def fetch_new(last_id):
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(
        "SELECT id, title, coalesce(context,''), "
        "coalesce(raw_text,''), score, coalesce(recommendation,''), "
        "cluster_key "
        "FROM atlas.scattered_captures "
        "WHERE status='raw' AND id > %s ORDER BY id", (last_id,))
    rows = cur.fetchall()
    c.close()
    return [{"id": r[0], "title": r[1], "context": r[2], "raw": r[3],
             "score": r[4], "recommendation": r[5], "cluster": r[6]}
            for r in rows]


# ------------------------------------------------------------------
# PLAIN-WORDS HEAD (Brian, 2026-10-26, capture #204: "the packet
# didn't make sense to me"). Every packet OPENS with a short head
# in ordinary language — what this is, what Brian said or what
# happened, and why it is in front of the board — and the existing
# bookkeeping (provenance, dilemma, judge questions, source) sits
# BELOW it. The head is composed deterministically from the
# captures' own titles, contexts, and raw text, Brian's quoted
# words first. If the deterministic head fails the plainness test
# below, the clerk may ask Morpheus (the fleet's drafting hands —
# llama-server at 127.0.0.1:11437, the board's own endpoint per
# board/config/brian.yaml) for a constrained restatement: restate
# only, no new facts. If the model is unreachable, slow, or its
# text fails the same test, the code head ships — a head NEVER
# blocks a filing.
HEAD_MARKER = "IN PLAIN WORDS:"
MORPHEUS_URL = os.environ.get(
    "SC_MORPHEUS_URL", "http://127.0.0.1:11437/v1/chat/completions")
_MODEL_BUDGET = {"left": int(os.environ.get("SC_PLAIN_MODEL_MAX", "3"))}

_HEAD_JARGON = ("capture #", "scatter packet", "ssb", "wf1", "wf2",
                "wf3", "atlas.", "packeted", "triage",
                "mdm", "medallion", "observability", "golden record",
                "blast radius", "provenance", "stewardship")
_TAG_RE = re.compile(
    r"^(?:Q&A\s+)?(?:Q\d+\s+)?(?:RULING|ANSWER|STATUS|UPDATE|"
    r"CORRECTION|ASSESSMENT|NOTE|INTEL|RESEARCH|LANDSCAPE|"
    r"FIX ORDERED|ORDER|FINDING|QUESTION)\s*[:\-—]\s*", re.I)
_DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
def _find_brian_quote(raw):
    """Find Brian's quoted words in a capture's raw text with a
    plain scan (no backtracking-prone regex): a 'Brian' mention,
    then a ':' or em-dash within the next 90 chars, then a quote
    mark; the quote runs to its closing mark, where a mark
    followed by a lowercase letter is a contraction and does not
    close it. Returns '' when nothing checks out."""
    if not raw:
        return ""
    low = raw.lower()
    pos = 0
    for _ in range(8):
        i = low.find("brian", pos)
        if i < 0:
            return ""
        pos = i + 5
        window = raw[i:i + 90]
        seps = [j for j, ch in enumerate(window) if ch in ":—"]
        s = -1
        for cand in seps:
            rest_c = window[cand + 1:]
            k = 0
            while k < len(rest_c) and rest_c[k] in " \t":
                k += 1
            if k < len(rest_c) and rest_c[k] in "'\"":
                s = cand
                break
        if s < 0:
            continue
        rest = window[s + 1:]
        k = 0
        while k < len(rest) and rest[k] in " \t":
            k += 1
        mark = rest[k]
        start = i + s + 1 + k + 1
        out = []
        j = start
        while j < len(raw) and j - start <= 900:
            ch = raw[j]
            if ch == mark:
                nxt = raw[j + 1] if j + 1 < len(raw) else ""
                if not nxt.islower():
                    break
            if ch == "\n" and raw[j + 1:j + 2] == "\n":
                break
            out.append(ch)
            j += 1
        q = "".join(out).strip()
        if len(q) >= 15 and _quote_ok(q):
            return q
    return ""


def _quote_ok(q):
    """A real Brian quote, not a fragment of Muse's prose: not a
    possessive stub ('s own record...'), no all-caps header pair
    in its opening, no filing provenance."""
    if re.match(r"^[a-z]\s", q):
        return False
    if re.search(r"\b[A-Z]{3,}\s+[A-Z]{3,}\b", q[:200]):
        return False
    if "filed by Muse" in q.lower()[:60]:
        return False
    return True


def _trim_words(text, limit):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for sep in (". ", "! ", "? "):
        i = cut.rfind(sep)
        if i >= limit // 2:
            return cut[:i + 1]
    i = cut.rfind(" ")
    return (cut[:i] if i > 0 else cut).rstrip(",;:") + "…"


def _plain_clause(title):
    """The capture's title, filing tags stripped, as one plain
    sentence. Titles in this house already state the substance
    ('common dump for ALL nodes...'); the tags ('Q&A Q5 RULING:')
    are the bookkeeping Brian could not read past."""
    t = re.sub(r"\s+", " ", (title or "")).strip()
    prev = None
    while prev != t:
        prev = t
        t = _TAG_RE.sub("", t).strip()
    t = t.replace(" + ", ", and ").replace(";", ",")
    t = re.sub(r"\s+", " ", t).strip(" -—")
    if not t:
        return ""
    if t[-1] not in ".?!":
        t += "."
    return t[0].upper() + t[1:]


def _first_sentences(text, limit=320, count=2):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if not text:
        return ""
    out = []
    for sent in re.split(r"(?<=[.!?])\s+", text):
        s = sent.strip()
        if not s:
            continue
        letters = [ch for ch in s if ch.isalpha()]
        if (letters and len(s) > 12
                and sum(ch.isupper() for ch in letters) / len(letters)
                > 0.6):
            continue  # an all-caps header line, not prose
        if s.lower().startswith(("filed by", "context:", "source:")):
            continue
        s = re.sub(r"^[A-Z][A-Z /-]{2,30}(\([^)]*\))?:\s+", "", s)
        if s:
            s = s[0].upper() + s[1:]
        out.append(s)
        if len(out) >= count:
            break
    return _trim_words(" ".join(out), limit)


def _trim_quote(q, limit=480):
    """Trim Brian's quoted words at sentence ends, keeping at
    least through the first sentence that carries the decision
    ('we need', 'so yes', 'i want', 'should', 'must') — the
    ruling usually sits at the end of his reasoning, and a head
    that keeps only the problem statement misleads."""
    q = re.sub(r"\s+", " ", (q or "")).strip()
    if len(q) <= limit:
        return q
    sents = re.split(r"(?<=[.!?])\s+", q)
    markers = ("we need", "so yes", "i want", "should", "must")
    out = ""
    for s in sents:
        out = (out + " " + s).strip()
        if (any(mk in s.lower() for mk in markers)
                and len(out) >= 120):
            break
        if len(out) >= limit:
            break
    if len(out) > limit:
        out = _trim_words(out, limit)
    return out


def _what_said(m):
    """(label, text): Brian's own quoted words when the capture
    carries them; otherwise the first plain sentences of the
    filing, labelled as what happened."""
    raw = m.get("raw") or ""
    dm = (_DATE_RE.search(m.get("context") or "")
          or _DATE_RE.search(raw))
    date = dm.group(1) if dm else ""
    q = _find_brian_quote(raw)
    if q:
        when = f"On {date}: " if date else ""
        return "WHAT BRIAN SAID:", f"{when}\"{_trim_quote(q)}\""
    body = _first_sentences(raw)
    if body:
        return "WHAT HAPPENED:", body
    ctx = _first_sentences(m.get("context") or "", 280, 2)
    if ctx:
        return "WHAT HAPPENED:", ctx
    return ("WHAT HAPPENED:",
            "This was filed to the Intel Bridge for the board "
            "to look at.")


def _why_here(members):
    titles = " ".join((m.get("title") or "") for m in members).lower()
    if "ruling" in titles or "ruled" in titles or "ordered" in titles:
        return ("Brian has already decided this. It is here so the "
                "board can judge whether the decision becomes "
                "planned work, waits for its moment, or is set "
                "aside — and what would settle that.")
    if "?" in titles or "question" in titles:
        return ("It is here so the board can judge the question "
                "and bring back a recommendation. The ruling "
                "itself stays Brian's.")
    return ("It is here so the board can look at it and judge: "
            "does it become planned work, wait for its moment, "
            "or get set aside — and what would settle that?")


def _head_plain_enough(head):
    """The plainness test, in words: no filing jargon outside
    Brian's own quoted words, no run-on lines, a real 'what this
    is' line, and at least two full sentences."""
    low = head.lower()
    stripped = re.sub(r'"[^"]*"', '""', low)  # quoted words exempt
    # Word-boundary matching: a plain substring test flags the
    # fleet's own name ("SuccessBrian" contains "ssb").
    if any(re.search(r"(?<![a-z0-9])" + re.escape(j) + r"(?![a-z0-9])",
                     stripped) for j in _HEAD_JARGON):
        return False
    if any(len(line) > 560 for line in head.splitlines()):
        return False
    what = [l for l in head.splitlines()
            if l.startswith("WHAT THIS IS:")]
    if not what or len(what[0]) > 480:
        return False
    return len(re.findall(r"[.!?]", head)) >= 2


def _model_head(members):
    """Morpheus restatement, constrained to the captures' own
    facts. Returns a full head (marker first) or None."""
    if _MODEL_BUDGET["left"] <= 0:
        return None
    _MODEL_BUDGET["left"] -= 1
    src = []
    for m in members:
        src.append(f"TITLE: {m.get('title', '')}")
        if m.get("context"):
            src.append("CONTEXT: " + m["context"][:700])
        if m.get("raw"):
            src.append("TEXT: " + m["raw"][:1300])
    prompt = (
        "Write exactly three short parts, each starting with its "
        "label, in plain ordinary words a tired person can follow "
        "at a glance:\n"
        "WHAT THIS IS: one sentence saying what this filing is "
        "about.\n"
        "WHAT BRIAN SAID: one or two sentences saying what Brian "
        "said or decided, or what happened if he did not speak.\n"
        "WHY IT IS HERE: one sentence — the board is asked to "
        "judge whether this becomes planned work, waits for its "
        "moment, or is set aside.\n\nTEXT:\n" + "\n".join(src))
    payload = {"model": "morpheus",
               "messages": [
                   {"role": "system",
                    "content": "You restate text in plain, ordinary "
                               "words. Use ONLY facts in the text "
                               "given. Never add facts, names, "
                               "numbers, or opinions that are not "
                               "there. Short sentences. No jargon."},
                   {"role": "user", "content": prompt}],
               "temperature": 0.2, "max_tokens": 260}
    try:
        req = urllib.request.Request(
            MORPHEUS_URL, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=150) as r:
            out = json.load(r)
        text = out["choices"][0]["message"]["content"].strip()
    except Exception:
        return None
    if not text.startswith("WHAT THIS IS:"):
        return None
    head = HEAD_MARKER + "\n" + text
    return head if _head_plain_enough(head) else None


def plain_head(members, allow_model=True):
    """The plain-words head for a packet. Returns (head, how)
    where how is 'code' or 'morpheus'."""
    whats = []
    for m in members:
        clause = _plain_clause(m.get("title") or "")
        if clause and clause not in whats:
            whats.append(clause)
    what = _trim_words(" ".join(whats), 460)
    if len(members) > 1:
        what += (f" (This packet pulls together {len(members)} "
                 f"related filings.)")
    lines = [HEAD_MARKER, f"WHAT THIS IS: {what}"]
    said = []
    for m in members:
        label, text = _what_said(m)
        line = f"{label} {text}"
        if line not in said:
            said.append(line)
        if len(said) >= 2:
            break
    lines.extend(said)
    lines.append("WHY IT IS HERE: " + _why_here(members))
    head = "\n".join(lines)
    if _head_plain_enough(head):
        return head, "code"
    if allow_model:
        mh = _model_head(members)
        if mh:
            return mh, "morpheus"
    return head, "code"




def packet_text(members):
    lines = []
    head, _how = plain_head(members)
    lines.append(head)
    lines.append("")
    titles = "; ".join(m["title"] for m in members)
    lines.append(f"SCATTER PACKET — {titles}")
    lines.append("")
    lines.append("WHY IT MATTERS:")
    for m in members:
        why = (m["context"] or m["raw"] or "").strip()
        if why:
            lines.append(f"- (capture #{m['id']}) {why[:600]}")
        if m["recommendation"]:
            lines.append(f"- SSB triage read: {m['recommendation']}"
                         + (f" (score {m['score']})" if m["score"]
                            is not None else ""))
    lines.append("")
    lines.append("THE DILEMMA: does this tangent deserve promotion "
                 "into planned work, parking until its moment, or "
                 "discard — and what would settle it? (The ruling "
                 "itself stays Brian's under SSB doctrine; the "
                 "board's job is to look, judge the questions, and "
                 "bring back a recommendation.)")
    lines.append("")
    # SPLIT PACKET (Brian 2026-10-31): the easy questions are the
    # clerk's groundwork for the answer/decide stage. They live in
    # details.easy_questions (file_packet below) and the harness
    # delivers them at that stage only — they are NOT printed on
    # the first-read page, where the board was handing them back
    # as its own questions.
    blog_ctxs = [m.get("_blog_context") for m in members
                 if m.get("_blog_context")]
    if blog_ctxs:
        lines.append("BLOG CONTEXT (attached by the clerk — "
                     "registered blog named in this packet):")
        seen = set()
        for ctx in blog_ctxs:
            if ctx["slug"] not in seen:
                seen.add(ctx["slug"])
                lines.append("- " + blog_context_line(ctx))
        lines.append("")
    imps = [m.get("_improvement") for m in members
            if m.get("_improvement")]
    if imps:
        lines.append("IMPROVEMENT WATCH (clerk — Brian's words in this "
                     "packet read as an ecosystem improvement ask. Per "
                     "Brian 2026-10-31 the clerk owes the answers: is "
                     "Brian asking for an improvement, what is the "
                     "current build of the desk/plugin named, does it "
                     "do what Brian needs, is it doing it well, can it "
                     "do better):")
        seen = set()
        for imp in imps:
            subj = ", ".join(imp["subjects"]) or "the ecosystem"
            line = (f"- improvement ask naming {subj} "
                    f"('{imp['phrases'][0]}')")
            if line not in seen:
                seen.add(line)
                lines.append(line)
        lines.append("")
    lines.append("SOURCE: atlas.scattered_captures "
                 + ", ".join(f"#{m['id']}" for m in members))
    return "\n".join(lines)


def file_packet(members, dry_run=False):
    ids = "-".join(str(m["id"]) for m in members)
    key = f"task:ssb-packet-{ids}"
    title = ("Scatter packet: " + members[0]["title"])[:180]
    details = {
        "question": packet_text(members),
        "why_it_matters": (members[0]["context"]
                           or members[0]["raw"] or "")[:600],
        "dilemma": "promote into planned work, park, or discard — "
                   "and what research settles it",
        "easy_questions": EASY_QUESTIONS,
        "source_captures": [m["id"] for m in members],
        "theme": "scatter",
        "found_by": "scatter-clerk",
        "clerk_sort": [
            {"capture": m["id"], "route": "wf1-board",
             "reasons": m["_sort"][1],
             "blog_context": m.get("_blog_context")}
            for m in members if "_sort" in m],
        "blog_context": [m["_blog_context"] for m in members
                         if m.get("_blog_context")],
    }
    if dry_run:
        print(f"[dry-run] would file {key}: {title}")
        print(details["question"][:800])
        return key
    r = subprocess.run(
        ["python3", ATLAS_PY, "add-node", key, "atlas_task", title,
         "--status", "queued", "--details", json.dumps(details)],
        capture_output=True, text=True)
    if r.returncode != 0:
        # FIX #7 (2026-12-02 clerk dig): the kick-aside law —
        # a failed packet filing never aborts the sweep and
        # never loses the group. The CLI's usual failure
        # ('no results to fetch', 48 historical occurrences)
        # is a packet that already exists: then the filing
        # already happened and the key is the answer. Failing
        # that, insert the node directly. Failing even that,
        # record the failure and return None — the captures
        # stay raw-below-watermark, which clerk status counts
        # as undispositioned: visible, never silently dropped.
        if _packet_node_exists(key):
            return key
        if _insert_packet_node(key, title, details):
            print(f"packet {key}: add-node CLI failed "
                  f"({r.stderr[:120]!r}); filed by direct "
                  f"insert fallback")
            return key
        try:
            c = pm_core.conn()
            cur = c.cursor()
            pm_core.decide(
                cur, "scatter-clerk",
                f"Packet filing FAILED for {key} (captures "
                f"{[m['id'] for m in members]}): add-node CLI "
                f"error {r.stderr[:200]!r} and the direct "
                f"insert fallback failed too. The captures "
                f"remain undispositioned and visible in clerk "
                f"status until a sweep files them.",
                origin="system")
            c.commit()
            c.close()
        except Exception:
            pass
        print(f"packet {key}: FILING FAILED — recorded; "
              f"captures remain undispositioned")
        return None
    return key


def _packet_node_exists(key):
    try:
        c = pm_core.conn()
        cur = c.cursor()
        cur.execute("SELECT 1 FROM atlas.nodes WHERE "
                    "node_key=%s", (key,))
        ok = cur.fetchone() is not None
        c.close()
        return ok
    except Exception:
        return False


def _insert_packet_node(key, title, details):
    try:
        c = pm_core.conn()
        cur = c.cursor()
        cur.execute("SELECT 1 FROM atlas.nodes WHERE "
                    "node_key=%s", (key,))
        if cur.fetchone() is None:
            cur.execute(
                "INSERT INTO atlas.nodes (node_key, node_type, "
                "name, status, details) VALUES (%s, "
                "'atlas_task', %s, 'queued', %s::jsonb)",
                (key, title, json.dumps(details)))
            c.commit()
        c.close()
        return True
    except Exception:
        return False


def is_wf3(cap):
    """Back-compat wrapper: the clerk's sort decides (classify)."""
    return classify(cap)[0] == "wf3"


def fetch_capture(cid):
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(
        "SELECT id, title, coalesce(context,''), "
        "coalesce(raw_text,''), score, coalesce(recommendation,''), "
        "cluster_key, status "
        "FROM atlas.scattered_captures WHERE id = %s", (cid,))
    r = cur.fetchone()
    c.close()
    if not r:
        return None
    return {"id": r[0], "title": r[1], "context": r[2], "raw": r[3],
            "score": r[4], "recommendation": r[5], "cluster": r[6],
            "status": r[7]}


def _wf3_subject(title):
    """The subject determine() routes on: the title minus the
    producer's filing tags (INTEL —, VIDEO:, ...)."""
    s = re.sub(r"^INTEL\s*[—-]\s*", "", title or "")
    s = re.sub(r"^(VIDEO|PAGE|PRICE|WEB|RESEARCH)\s*:\s*", "", s,
               flags=re.I)
    return s.strip() or (title or "")


def _wf3_mark(cap_id, recommendation, slug=None):
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(
        "UPDATE atlas.scattered_captures SET status='triaged', "
        "triaged_at=now(), recommendation=%s, workspace_slug=%s "
        "WHERE id=%s", (recommendation, slug, cap_id))
    c.commit()
    c.close()


def _wf3_kick(cap, reason, dry_run=False):
    """Kick-aside to Workflow #2: an atlas task for Altair carrying
    the filing failure. The clerk never forces a misfit and never
    drops one silently."""
    key = f"task:wf3-kickaside-{cap['id']}"
    title = (f"WF3 filing failed for capture #{cap['id']} — "
             f"Altair to place: {cap['title']}")[:180]
    details = {
        "question": (
            f"Workflow #3 (the keeping workflow) could not file "
            f"Intel Bridge capture #{cap['id']} ('{cap['title']}')."
            f"\n\nREASON: {reason}\n\nCONTEXT: "
            f"{(cap['context'] or '')[:800]}\n\nINTEL: "
            f"{(cap['raw'] or '')[:2000]}\n\nAltair: file this intel "
            f"into its proper knowledge home (or create the "
            f"workspace it waits on), then close this task."),
        "theme": "wf3-kickaside",
        "found_by": "scatter-clerk-wf3",
        "source_captures": [cap["id"]],
    }
    if dry_run:
        print(f"[dry-run] would kick capture #{cap['id']} -> {key} "
              f"({reason})")
        return key
    r = subprocess.run(
        ["python3", ATLAS_PY, "add-node", key, "atlas_task", title,
         "--status", "queued", "--details", json.dumps(details)],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"kick-aside add-node failed: "
                           f"{r.stderr[:300]}")
    _wf3_mark(cap["id"], "wf3-kicked-to-wf2")
    return key


PRICE_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.price_intel (
    id BIGSERIAL PRIMARY KEY,
    capture_id INT NOT NULL,
    item TEXT NOT NULL,
    amount NUMERIC,
    currency TEXT NOT NULL DEFAULT 'USD',
    source_label TEXT,
    source_url TEXT,
    statement TEXT,
    checked_on DATE,
    valid_until TIMESTAMPTZ NOT NULL,
    in_stock BOOLEAN,
    stock_text TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
)
"""
PRICE_ALTERS = [
    "ALTER TABLE successbrian_os.price_intel "
    "ADD COLUMN IF NOT EXISTS in_stock BOOLEAN",
    "ALTER TABLE successbrian_os.price_intel "
    "ADD COLUMN IF NOT EXISTS stock_text TEXT",
]
# STOCK IS TRACKED TOO (Brian, 2026-10-25: "we also want to track
# inventories if known... so see if we can find out if things are
# sold out. eventually all 680M's will be sold out. then at some
# point all 780M's will be sold out"). Every price observation
# records the stock state WHEN THE FILING STATES ONE: in_stock
# true/false, with the exact phrase that carried it (stock_text)
# for audit. Unknown stays NULL — not knowing is not the same as
# sold out. A sold-out observation is still an observation (the
# price archived with its date, per Brian's market-price rule);
# it is simply never a current offer. The generational sell-out
# (a whole chip class going dark) is read from the series.
# PRICES ARE DATABASE STATE (Brian, 2026-10-25: "prices themselves
# kept in databases — not anythingllm"). A price capture's FACTS
# are extracted into successbrian_os.price_intel rows — queryable,
# comparable over time — and NO AnythingLLM document is created
# for them. (The capture's full text already lives in PostgreSQL
# in atlas.scattered_captures; the AnythingLLM copy was the
# redundant one.) The curated domain registers (dealsdesk's
# price_reference and the tracker tables) stay separate;
# price_intel is the bridge's general price shelf, every row
# linked back to its capture.


def _price_amount(amt, suffix):
    """One parsed title amount with its magnitude suffix
    applied: k/K = thousands, m/M = millions. Titles state
    prices the way people write them ('$250k', '$1.4M'); before
    2026-11-15 the parser dropped the suffix and recorded
    $250k as 250.0 — a 1000x-wrong shelf row (capture #1834)."""
    v = float(amt.replace(",", ""))
    if suffix in ("k", "K"):
        v *= 1000.0
    elif suffix in ("m", "M"):
        v *= 1000000.0
    return v


def _price_points(cap):
    """Headline price points from the capture's title:
    '$999.59 at Walmart' pairs first; bare $ amounts otherwise.
    A pairing is only recorded when the title states it — the
    clerk never invents which price belongs to which source.
    Figure amounts (the figure guard: scale words, aggregate
    words) are skipped — '$800M chip sales' is a business
    figure, not a price point."""
    title = cap.get("title") or ""
    points = []
    for m in re.finditer(
            r"\$([\d,]+(?:\.\d{1,2})?)([kKmM])?\s*"
            r"(?:at|from)\s*([^,;·—–(-]+)",
            title):
        if _after_is_figure(title[m.end(1):], aggregate=True):
            continue
        try:
            points.append((_price_amount(m.group(1),
                                         m.group(2)),
                           m.group(3).strip() or None))
        except ValueError:
            pass
    if not points:
        for m in re.finditer(
                r"\$([\d,]+(?:\.\d{1,2})?)([kKmM])?", title):
            if _after_is_figure(title[m.end(1):],
                                aggregate=True):
                continue
            try:
                points.append((_price_amount(m.group(1),
                                             m.group(2)), None))
            except ValueError:
                pass
    return points


def _item_name(cap):
    s = _wf3_subject(cap.get("title") or "")
    s = re.sub(r"\s*\((?:checked|retrieved)[^)]*\)\s*$", "", s)
    if "$" in s:
        # The item is named in the dash-segment that carries the
        # first price ("GMKtec K15 at $869.99 ...") — or, when
        # that segment starts with the price itself, in the
        # segment just before it ("GMKtec K11 mini PC — $999.59
        # at Walmart").
        segs = [p.strip() for p in re.split(r"\s*[—–]\s*", s)
                if p.strip()]
        for i, seg in enumerate(segs):
            if "$" in seg:
                head = re.split(r"\s+(?:at|for)\s*(?=\$)", seg)[0]
                head = head.split("$")[0].strip(" -—–(")
                if head and "," not in head:
                    s = head
                elif i > 0:
                    # No usable head — or a comma-fragment head
                    # ("specs, pricing ($250k ...)" — a descriptor
                    # list, not an item name; capture #1834,
                    # 2026-11-15): the item is the segment before
                    # the price segment.
                    s = segs[i - 1]
                elif head:
                    s = head
                break
    return s.strip() or (cap.get("title") or "")[:120]


def _source_url(cap):
    m = re.search(r"https?://[^\s)]+", cap.get("context") or "")
    return m.group(0) if m else None


def _record_filing(cap_id, home, doc_filename, kind, checked,
                   valid_until):
    # Forever rule (Brian, 2026-10-28): a filing attached to a
    # living published asset carries NO expiry. Prices exempt
    # from the exemption (database state, own recheck design).
    attached = (None if kind == "price"
                else attached_asset_for(cap_id))
    if attached:
        valid_until = None
    c = pm_core.conn()
    cur = c.cursor()
    _ensure_filings_schema(cur)
    cur.execute(
        "INSERT INTO successbrian_os.wf3_filings "
        "(capture_id, workspace_slug, doc_filename, kind, "
        "checked_on, valid_until, attached_asset) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s) "
        "ON CONFLICT (capture_id) DO UPDATE SET "
        "workspace_slug = EXCLUDED.workspace_slug, "
        "doc_filename = EXCLUDED.doc_filename, "
        "kind = EXCLUDED.kind, checked_on = EXCLUDED.checked_on, "
        "valid_until = EXCLUDED.valid_until, "
        "attached_asset = EXCLUDED.attached_asset, "
        "recheck_requested_at = NULL",
        (cap_id, home, doc_filename, kind, checked, valid_until,
         attached))
    c.commit()
    c.close()


PRICE_TREND_DDL = """
DROP VIEW IF EXISTS successbrian_os.price_trend;
CREATE VIEW successbrian_os.price_trend AS
SELECT item, observed_on, amount, source_label, in_stock,
       CASE WHEN prev_capture IS DISTINCT FROM capture_id
            THEN amount - prev_amount END AS change_from_prev,
       capture_id
FROM (
    SELECT item, checked_on AS observed_on, amount,
           source_label, in_stock, capture_id,
           lag(amount) OVER w AS prev_amount,
           lag(capture_id) OVER w AS prev_capture
    FROM successbrian_os.price_intel
    WHERE amount IS NOT NULL
    WINDOW w AS (PARTITION BY item, coalesce(source_label, '')
                 ORDER BY checked_on, capture_id)
) s
ORDER BY item, observed_on, capture_id
"""
# change_from_prev compares ACROSS observations only: two price
# points from the SAME capture (e.g. the endpoints of a range)
# are one observation, never a movement.
# TIMESTAMPS ARE THE TREND (Brian, 2026-10-25: "we keep timestamps
# on price data so we can see pricing trends over time" — the same
# rule as his 2026-10-23 market-price DB rule for DealsDesk).
# Every price row carries its OBSERVATION date (checked_on): the
# date the price was actually seen, never silently the filing
# date — when a filing doesn't state one, the effective date is
# the filing date and that is what gets recorded, so no row ever
# lacks an observation time. Rows are observations: a recheck
# files a NEW capture with NEW rows, and nothing ever rewrites an
# old observation. The only delete in this module clears a single
# capture's own rows so re-filing the SAME observation stays
# idempotent. price_trend reads the series per item + source.


_SOLD_OUT_PHRASES = ["sold out", "out of stock", "delisted",
                     "no longer available", "back-order",
                     "backorder", "discontinued"]
_IN_STOCK_PHRASES = ["verified in stock", "in stock",
                     "available now", "in-stock"]


def _stock_signal(cap):
    """The filing's stated stock state: (True|False|None, phrase).
    A sold-out phrase wins over a generic in-stock mention (the
    sold-out statement is the deliberate one; 'in stock' also
    appears inside statements of Brian's price RULE). A phrase
    immediately negated ('not sold out') doesn't count."""
    text = " ".join([cap.get("title") or "",
                     cap.get("context") or "",
                     cap.get("raw") or ""]).lower()
    def _unnegated(phrase):
        i = text.find(phrase)
        while i != -1:
            before = text[max(0, i - 14):i]
            if not re.search(r"(not|never|isn't|isnt)\s+$", before):
                return True
            i = text.find(phrase, i + 1)
        return False
    for phrase in _SOLD_OUT_PHRASES:
        if _unnegated(phrase):
            return False, phrase
    for phrase in _IN_STOCK_PHRASES:
        if _unnegated(phrase):
            return True, phrase
    return None, None


PRICE_LATEST_DDL = """
DROP VIEW IF EXISTS successbrian_os.price_latest;
CREATE VIEW successbrian_os.price_latest AS
SELECT DISTINCT ON (item, coalesce(source_label, ''))
       item, source_label, amount, checked_on AS observed_on,
       in_stock, stock_text, valid_until, capture_id
FROM successbrian_os.price_intel
ORDER BY item, coalesce(source_label, ''),
         checked_on DESC, capture_id DESC
"""
# price_latest = the shelf's current state per item + source:
# the newest observation, its price, and whether it was in stock
# when seen. A row with in_stock = false is a sold-out shelf —
# archived, dated, and never a current offer.


def _write_price_rows(cap, checked, valid_until):
    """Insert the capture's price rows; returns the row count.
    At least one row is always written (amount NULL when the
    filing states no parseable headline price) so the shelf
    holds the statement and its dates even then."""
    points = _price_points(cap) or [(None, None)]
    item = _item_name(cap)
    url = _source_url(cap)
    statement = (cap.get("title") or "")[:300]
    in_stock, stock_text = _stock_signal(cap)
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(PRICE_DDL)
    for alter in PRICE_ALTERS:
        cur.execute(alter)
    cur.execute(PRICE_TREND_DDL)
    cur.execute(PRICE_LATEST_DDL)
    cur.execute("DELETE FROM successbrian_os.price_intel "
                "WHERE capture_id = %s", (cap["id"],))
    for amount, label in points:
        cur.execute(
            "INSERT INTO successbrian_os.price_intel "
            "(capture_id, item, amount, source_label, source_url, "
            "statement, checked_on, valid_until, in_stock, "
            "stock_text) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (cap["id"], item, amount, label, url, statement,
             checked, valid_until, in_stock, stock_text))
    c.commit()
    c.close()
    return len(points)



def _kindex_register(cap, kind, slug=None, filename=None, doc_text=None):
    """ONE WRITE PATH (Brian, 2026-10-25, capture #174): every kept
    filing is registered in the master index (board/kindex.py) —
    index record first, canonical ID carried by the document.
    Guarded: a registration failure never breaks the sweep; the
    reconcile job catches the unlinked item later."""
    try:
        import kindex as _kx
        return _kx.register(
            subject=f"intel-capture-{cap['id']}",
            title=cap["title"], kind=f"intel-{kind}", status="current",
            workspace=slug, filename=filename,
            source_capture_id=cap["id"], doc_text=doc_text)
    except Exception as e:
        print(f"[kindex] registration for capture #{cap['id']} failed "
              f"(sweep continues; reconcile will catch it): "
              f"{type(e).__name__}: {e}")
        return None


# SERVES LINKS (Brian, 2026-12-02: "I don't want restrictive
# storing of the data — any piece of intel can serve multiple
# pieces: content ideas, pricing ideas, trade ideas, all in a
# single piece of intel"). A filing is STORED ONCE, in its one
# canonical home — and at filing time the clerk records every
# purpose it serves in successbrian_os.wf3_serves, each with
# the signal that earned it, so any desk can pull everything
# that serves it. Signals are the clerk's usual kind: named,
# deterministic, and stated in the basis — the home itself, the
# filing's branches, the graph's own supports edges, and title
# words. A serves failure never fails a filing.
SERVES_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.wf3_serves (
    capture_id integer NOT NULL,
    purpose text NOT NULL,
    basis text,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (capture_id, purpose)
)"""

_CONTENT_TITLE = re.compile(
    r"(?i)\b(blog|video|episode|article|podcast|newsletter|reel)\b")


def serves_for(cap, slug, kind):
    """The purposes one filing serves, as (purpose, basis)."""
    out = []
    title = cap.get("title") or ""
    hay = (title + " " + (cap.get("context") or "")).lower()
    if slug and slug != "db:price_intel":
        out.append(("reference",
                    f"filed document in {slug}"))
    if kind == "price" or _price_points(cap):
        out.append(("pricing",
                    "price branch: price points on the shelf"
                    if kind == "price" else
                    "title carries price points"))
    if (slug and "blog" in slug) or _CONTENT_TITLE.search(title):
        out.append(("content",
                    "content home or content signal in the "
                    "title (blog/video/episode/article/podcast/"
                    "newsletter/reel)"))
    if slug == "tradesdesk" or "tradesdesk" in hay:
        out.append(("trades",
                    "TradesDesk home or named in the filing"))
    goals_hit = slug == "business-goals"
    if slug and not goals_hit:
        try:
            c = pm_core.conn()
            cur = c.cursor()
            cur.execute(
                "SELECT 1 FROM atlas.edges WHERE "
                "from_node=%s AND to_node=%s AND "
                "edge_type='supports'",
                (f"allm:{slug}", "allm:business-goals"))
            goals_hit = cur.fetchone() is not None
            c.close()
        except Exception:
            goals_hit = False
    if goals_hit:
        out.append(("goals",
                    "the filing's home supports goal analysis "
                    "in the graph"))
    return out


def _record_serves(cap, slug, kind):
    try:
        c = pm_core.conn()
        cur = c.cursor()
        cur.execute(SERVES_DDL)
        for purpose, basis in serves_for(cap, slug, kind):
            cur.execute(
                "INSERT INTO successbrian_os.wf3_serves "
                "(capture_id, purpose, basis) VALUES (%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (cap["id"], purpose, basis))
        c.commit()
        c.close()
    except Exception as e:
        print(f"serves recording failed for capture "
              f"#{cap.get('id')} (filing stands): {e}")


def file_price_intel(cap, kind, checked, valid_until,
                     dry_run=False):
    """The price branch of Workflow #3: facts to the database,
    no AnythingLLM document."""
    points = _price_points(cap)
    if dry_run:
        print(f"[dry-run] would write {len(points) or 1} price "
              f"row(s) for capture #{cap['id']} -> "
              f"successbrian_os.price_intel "
              f"(valid until {valid_until.date().isoformat()})")
        return {"id": cap["id"], "outcome": "kept",
                "workspace": "db:price_intel", "detail": "dry-run",
                "kind": kind,
                "valid_until": valid_until.date().isoformat()}
    _kindex_register(cap, kind)
    n = _write_price_rows(cap, checked, valid_until)
    _wf3_mark(cap["id"], "wf3-kept", slug="db:price_intel")
    _record_filing(cap["id"], "db:price_intel", "price_intel",
                   kind, checked, valid_until)
    _record_serves(cap, "db:price_intel", kind)
    return {"id": cap["id"], "outcome": "kept",
            "workspace": "db:price_intel",
            "detail": f"{n} price row(s) in "
                      f"successbrian_os.price_intel",
            "kind": kind,
            "valid_until": valid_until.date().isoformat()}


def hold_list_unsorted(stored_filename, subject, capture_id,
                       candidates, why, held_path=HELD_LIST):
    """Append one held-list entry for a document just filed
    into the unsorted intake tray (B26: check 532 must see a
    filing as accounted the moment it lands, not only after
    the next resort run rewrites the snapshot). The entry
    matches resort_unsorted.py's held shape exactly; resort's
    wholesale rewrite re-derives it, so an entry here is never
    authoritative — it only closes the staleness window. The
    write is atomic (temp file + os.replace) and idempotent
    (a filename already listed is not duplicated). Returns
    True when the entry is present afterwards, False on any
    error — a hold-list failure must never fail the filing
    itself, which already succeeded."""
    entry = {"filename": stored_filename,
             "subject": (subject or "")[:160],
             "capture_id": capture_id,
             "candidates": list(candidates or []),
             "why": (why or "")[:200]}
    try:
        try:
            with open(held_path) as f:
                held = json.load(f)
            if not isinstance(held, list):
                held = []
        except (FileNotFoundError, ValueError):
            held = []
        if any(h.get("filename") == stored_filename for h in held):
            return True
        held.append(entry)
        tmp = held_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(held, f, indent=1)
        os.replace(tmp, held_path)
        return True
    except Exception as e:
        print(f"[held-list] could not hold-list "
              f"{stored_filename}: {type(e).__name__}: {e}")
        return False


def held_list_selftest():
    """B26 selftest: the filing-time held-list append, run
    against a disposable path — never the live held list.
    Proves append, idempotency, corrupt-file recovery, and
    the resort-shaped entry. Prints HELD_LIST_SELFTEST_OK
    when all probes pass."""
    import tempfile
    failures = []

    def _check(name, ok):
        print(("PASS " if ok else "FAIL ") + name)
        if not ok:
            failures.append(name)

    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "held-list.json")
        fn = ("intel-capture-999999.md-aaaaaaa-1111-2222-"
              "3333-444444444444.json")
        ok = hold_list_unsorted(fn, "Probe subject", 999999,
                                ["probe-workspace"], "router held it",
                                held_path=path)
        _check("append-creates-list", ok)
        held = json.load(open(path))
        _check("one-entry", len(held) == 1)
        _check("entry-shape", held[0].get("filename") == fn
               and held[0].get("capture_id") == 999999
               and held[0].get("subject") == "Probe subject"
               and held[0].get("candidates") == ["probe-workspace"]
               and "router held it" in held[0].get("why", ""))
        ok = hold_list_unsorted(fn, "Probe subject", 999999,
                                ["probe-workspace"], "router held it",
                                held_path=path)
        _check("idempotent-reappend",
               ok and len(json.load(open(path))) == 1)
        fn2 = ("intel-capture-999998.md-bbbbbbb-1111-2222-"
               "3333-444444444444.json")
        ok = hold_list_unsorted(fn2, "Second probe", 999998, [], "",
                                held_path=path)
        _check("second-entry-appends",
               ok and len(json.load(open(path))) == 2)
        with open(path, "w") as f:
            f.write("{not json")
        ok = hold_list_unsorted(fn, "Probe subject", 999999,
                                ["probe-workspace"], "router held it",
                                held_path=path)
        _check("corrupt-file-recovers",
               ok and len(json.load(open(path))) == 1)
    print("HELD_LIST_SELFTEST_" + ("FAILED" if failures else "OK"))
    return 1 if failures else 0


def file_wf3(cap, dry_run=False, sort_info=None):
    """File one intel capture into its knowledge home (WF3).

    Returns {"id", "outcome": kept|kicked, "workspace", "detail",
    and for kept filings "kind"/"valid_until"}. sort_info (route,
    reasons) from classify() is recorded in the filed document;
    None means a directed manual filing.

    Prices take the database branch (file_price_intel) — their
    facts are state, not a document. MIXED captures (price
    signals + a substantial result body) take BOTH branches:
    the price points are extracted as state AND the body is
    filed as a document (2026-11-15 repair, captures
    #1834/#1836 — the either/or branch silently lost the
    documents).
    """
    kind, days, basis = assess_shelf_life(cap)
    checked = _checked_on(cap)
    from datetime import date as _date, datetime as _dt, \
        timedelta as _td
    base = checked or _date.today()
    valid_until = _dt(base.year, base.month, base.day) \
        + _td(days=days)
    if kind == "price":
        substantial = len((cap.get("raw") or "").strip()) \
            >= SUBSTANCE_MIN_CHARS
        if not substantial:
            # The recorded observation date is the EFFECTIVE one
            # (stated checked date, else the filing date = base) —
            # a trend point is never left dateless.
            return file_price_intel(cap, kind, base, valid_until,
                                    dry_run=dry_run)
        # MIXED: extract the title price points onto the price
        # shelf (7-day price life), then fall through and file
        # the document as reference intel (its own shelf life).
        priced = bool(_price_points(cap))
        if priced:
            price_valid = _dt(base.year, base.month, base.day) \
                + _td(days=SHELF_LIFE_DAYS["price"])
            if dry_run:
                print(f"[dry-run] mixed capture #{cap['id']}: "
                      f"would also write price row(s) -> "
                      f"successbrian_os.price_intel "
                      f"(valid until "
                      f"{price_valid.date().isoformat()})")
            else:
                _write_price_rows(cap, base, price_valid)
        kind = "reference"
        days = SHELF_LIFE_DAYS["reference"]
        valid_until = _dt(base.year, base.month, base.day) \
            + _td(days=days)
        basis = (f"reference intel is valuable for {days} days "
                 f"(operating default); mixed capture — price "
                 f"signals plus a substantial result body: "
                 + ("price points extracted to price_intel on "
                    "the 7-day price shelf, " if priced else "")
                 + "document filed as reference")
    subject = _wf3_subject(cap["title"])
    if cap.get("_blog_context") is None:
        try:
            cap["_blog_context"] = match_blog(cap)
        except Exception:
            cap["_blog_context"] = None
    _blog_slug = (cap.get("_blog_context") or {}).get("slug")
    # COMPETITIVE ROUTING (Brian, 2026-12-07): SBOS
    # competitive intel has a ruled home — the dedicated
    # competitor body — and the competitive check's verdict
    # IS the route (the registry's ingest rule for that body
    # is what the check encodes). determine()/route_subject
    # keep full precedence for every other capture.
    comp = cap.get("_competitive")
    if comp is None:
        try:
            comp = match_competitive(cap)
        except Exception:
            comp = None
        cap["_competitive"] = comp
    comp_route = bool(comp and comp.get("scope") == "sbos")
    if comp_route:
        d = {"workspace": COMPETITIVE_WORKSPACE,
             "verdict": "competitive-intel",
             "why": comp["reason"]}
        slug = COMPETITIVE_WORKSPACE
    else:
        c = pm_core.conn()
        try:
            # Subject-extraction routing (2026-11-09
            # filing-flow repair): determine()'s ruled
            # routes keep full precedence; on intake the
            # subject is extracted from the capture's own
            # text (and the clerk's blog match) before
            # anything is allowed to land in unsorted.
            d = allm.route_subject(
                c, subject,
                extra_text=(cap["context"] or "") + "\n"
                           + (cap["raw"] or "")[:4000],
                blog_slug=_blog_slug)
        finally:
            c.close()
        slug = d.get("workspace") or d.get("proposed_slug")
    if not slug:
        reason = f"determine() returned no workspace ({d})"
        _wf3_kick(cap, reason, dry_run=dry_run)
        return {"id": cap["id"], "outcome": "kicked",
                "workspace": None, "detail": reason}
    live = allm.live_workspaces()
    if slug not in live:
        reason = (f"workspace '{slug}' determined "
                  f"(verdict {d.get('verdict')}) but not created in "
                  f"AnythingLLM yet — filing waits on its creation")
        _wf3_kick(cap, reason, dry_run=dry_run)
        return {"id": cap["id"], "outcome": "kicked",
                "workspace": slug, "detail": reason}
    if sort_info:
        sort_line = ("Clerk sort: Workflow #3 — "
                     + "; ".join(sort_info[1]))
    else:
        sort_line = "Clerk sort: manual filing (clerk file job)"
    assess_line = (
        f"Clerk assessment (the only one it makes): {basis}. "
        f"Checked {checked.isoformat() if checked else 'date not stated'}; "
        f"valuable until {valid_until.date().isoformat()} — "
        f"recheck after that date.")
    _blog_ctx = cap.get("_blog_context")
    blog_line = (("\nBlog context (attached by the clerk): "
                  + blog_context_line(_blog_ctx) + "\n")
                 if _blog_ctx else "")
    route_line = ""
    if d.get("candidates") is not None:
        route_line = f"Clerk routing: {d.get('why', '')}\n"
    if comp_route:
        route_line = ("Clerk routing: competitive-intel rule "
                      "(Brian, 2026-12-07) — "
                      + comp["reason"] + "\n")
    text = (f"# {cap['title']}\n\n"
            f"Intel Bridge capture #{cap['id']}, filed by Workflow "
            f"#3 (the keeping workflow).\n{sort_line}\n{route_line}{assess_line}\n"
            f"{blog_line}\n"
            f"## Context\n{cap['context'] or ''}\n\n"
            f"## Intel\n{cap['raw'] or ''}\n")
    filename = f"intel-capture-{cap['id']}.md"
    try:
        import kindex as _kx
        _cid = _kx.mint_id(f"intel-capture-{cap['id']}")
        text += (f"\nCanonical ID: {_cid} (master index: PostgreSQL "
                 f"successbrian_os.knowledge_index)\n")
    except Exception:
        pass
    if dry_run:
        print(f"[dry-run] would file capture #{cap['id']} -> "
              f"{slug}/{filename} ({assess_line})")
        if comp_route:
            file_competitive_questions(cap, comp, dry_run=True)
        return {"id": cap["id"], "outcome": "kept",
                "workspace": slug, "detail": "dry-run",
                "kind": kind,
                "valid_until": valid_until.date().isoformat()}
    try:
        loc = allm_embed.embed_latest(slug, filename, text)
    except Exception as e:
        reason = f"embed into '{slug}' failed: {type(e).__name__}: {e}"
        _wf3_kick(cap, reason, dry_run=dry_run)
        return {"id": cap["id"], "outcome": "kicked",
                "workspace": slug, "detail": reason}
    if slug == "unsorted" and loc:
        # B26: a filing into the unsorted intake tray is
        # accounted the moment it lands — hold-list it here so
        # check 532 never flags a just-filed capture as stray
        # while the resort snapshot is stale. A hold-list
        # failure is logged, never fatal: the filing already
        # succeeded, and the next resort run re-derives it.
        hold_list_unsorted(os.path.basename(loc), subject,
                           cap["id"], d.get("candidates"),
                           d.get("why"))
    _kindex_register(cap, kind, slug=slug, filename=filename,
                     doc_text=text)
    _wf3_mark(cap["id"], "wf3-kept", slug=slug)
    _record_filing(cap["id"], slug, filename, kind, checked,
                   valid_until)
    _record_serves(cap, slug, kind)
    comp_qs = []
    if comp_route:
        comp_qs = file_competitive_questions(
            cap, comp, dry_run=False)
        if comp_qs:
            print(f"competitive gap questions capture "
                  f"#{cap['id']}: "
                  + "; ".join(f"{q['area']}={q['outcome']}"
                              + (f"(#{q['qid']})" if q["qid"]
                                 else "")
                              for q in comp_qs))
    return {"id": cap["id"], "outcome": "kept",
            "workspace": slug, "detail": loc,
            "kind": kind,
            "valid_until": valid_until.date().isoformat(),
            "competitive_questions": comp_qs}


def send_due_rechecks(dry_run=False):
    """The shelf-life loop: kept intel whose valid-until has
    passed resurfaces ONCE as a recheck task for Altair
    (Workflow #2). Returns the list of task keys created."""
    c = pm_core.conn()
    cur = c.cursor()
    _ensure_filings_schema(cur)
    archived = archive_superseded_attached(cur)
    if archived:
        print(f"forever rule: archived {archived} "
              f"superseded attached filing(s)")
    c.commit()
    cur.execute(
        "SELECT f.capture_id, f.workspace_slug, f.kind, "
        "f.valid_until, sc.title FROM successbrian_os.wf3_filings f "
        "JOIN atlas.scattered_captures sc ON sc.id = f.capture_id "
        "WHERE f.valid_until < now() "
        "AND f.attached_asset IS NULL "
        "AND f.recheck_requested_at IS NULL "
        "AND f.superseded_by IS NULL ORDER BY f.valid_until")
    rows = cur.fetchall()
    c.close()
    keys = []
    for cid, slug, kind, valid_until, title in rows:
        key = f"task:wf3-recheck-{cid}"
        details = {
            "question": (
                f"RECHECK EXPIRED INTEL — capture #{cid} "
                f"('{title}'), kept by Workflow #3 in workspace "
                f"'{slug}'. Its {kind} intel passed its "
                f"valid-until date ({valid_until:%Y-%m-%d}); per "
                f"Brian's shelf-life rule it must be rechecked at "
                f"its source, not trusted. Altair: re-verify the "
                f"facts — INCLUDING whether the item is still in "
                f"stock or has sold out (state it in the filing; "
                f"stock is tracked alongside price) — file the "
                f"fresh result as a NEW capture noting 'recheck "
                f"of capture #{cid}', and close this task."),
            "theme": "wf3-recheck",
            "found_by": "scatter-clerk-wf3",
            "source_captures": [cid],
        }
        if dry_run:
            print(f"[dry-run] would send recheck for capture "
                  f"#{cid} -> {key}")
            keys.append(key)
            continue
        r = subprocess.run(
            ["python3", ATLAS_PY, "add-node", key, "atlas_task",
             (f"Recheck expired {kind} intel: capture #{cid} — "
              f"{title}")[:180],
             "--status", "queued", "--details", json.dumps(details)],
            capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"recheck add-node failed: "
                               f"{r.stderr[:300]}")
        c = pm_core.conn()
        cur = c.cursor()
        cur.execute(
            "UPDATE successbrian_os.wf3_filings SET "
            "recheck_requested_at = now() WHERE capture_id = %s",
            (cid,))
        c.commit()
        c.close()
        keys.append(key)
        print(f"recheck sent for capture #{cid} "
              f"(expired {valid_until:%Y-%m-%d}) -> {key}")
    return keys


# ------------------------------------------------------------------
# ORPHANED KEPT INTEL (found 2026-12-02, capture #4165): the gamma
# reap_infer classify leg can stamp a capture wf3-kept (status
# triaged) without the Workflow #3 filing ever happening \u2014 no
# document, no workspace, no filing row. The sweep's fetch_new
# reads only status='raw', so such a capture is invisible to the
# clerk forever: 175 captures were stranded this way, #1246
# through #4165. This pass is the self-healing counterpart: any
# wf3-kept capture with no filing row and no board packet is
# picked up here and given the disposition it was promised \u2014
# filed as intel when the clerk's own sort agrees, packeted for
# the board when it does not.
# ------------------------------------------------------------------

def _packeted_capture_ids():
    """Capture ids already holding a board packet (packet node
    keys embed their member ids, singles and groups alike)."""
    ids = set()
    c = pm_core.conn()
    try:
        cur = c.cursor()
        cur.execute(
            "SELECT node_key FROM atlas.nodes "
            "WHERE node_key LIKE 'task:ssb-packet-%'")
        for (k,) in cur.fetchall():
            for n in re.findall(r"\d+", k):
                ids.add(int(n))
    finally:
        c.close()
    return ids


def fetch_orphaned_kept(limit=50):
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(
        "SELECT sc.id FROM atlas.scattered_captures sc "
        "WHERE sc.recommendation = 'wf3-kept' "
        "AND sc.workspace_slug IS NULL "
        "AND NOT EXISTS (SELECT 1 FROM "
        "successbrian_os.wf3_filings f "
        "WHERE f.capture_id = sc.id) ORDER BY sc.id")
    ids = [r[0] for r in cur.fetchall()]
    c.close()
    packeted = _packeted_capture_ids()
    ids = [i for i in ids if i not in packeted]
    return [fetch_capture(i) for i in ids[:limit]]


def orphaned_kept_count():
    """The standing seam count: wf3-kept verdicts with no filing
    and no packet. Zero is healthy; anything else is the leak
    regrowing."""
    return len(fetch_orphaned_kept(limit=100000))


def _orphan_route(cap):
    """The orphan pass's sort. The clerk's own classify() governs
    — with one exception, learned on the 2026-12-02 audit of the
    175 healed captures: a substantial orphan (body at or above
    SUBSTANCE_MIN_CHARS) was judged wf3-kept by the reap leg and
    then re-judged into the board queue by the declaration gate
    alone, because its producer never stamped a marker the gate
    recognizes (TradesDesk intel, DealsDesk price watches,
    REAP DEEP reports). For a substantial orphan the reap
    verdict stands as its declaration: the clerk's job is to
    HOME it, not to re-judge it. Short orphans — the feed
    snippets — still take the clerk's sort exactly as the main
    sweep would give it."""
    route, reasons = classify(cap)
    if route == "wf3":
        return route, reasons
    body = len((cap.get("raw") or "").strip())
    if body >= SUBSTANCE_MIN_CHARS:
        return "wf3", reasons + [
            "orphan pass: the reap classify leg judged this "
            "capture wf3-kept and its body is substantial "
            f"({body} chars) — the verdict stands as its "
            "declaration; the clerk homes it instead of "
            "re-judging it into the board queue"]
    return route, reasons


def process_orphans(dry_run=False, limit=50):
    orphans = fetch_orphaned_kept(limit=limit)
    filed, packeted = [], []
    for cap in orphans:
        cap["_sort"] = _orphan_route(cap)
        if cap["_sort"][0] == "wf3":
            res = file_wf3(cap, dry_run=dry_run,
                           sort_info=cap["_sort"])
            filed.append(res)
            print(f"orphan wf3 {res['outcome']} capture "
                  f"#{res['id']} -> {res['workspace'] or 'wf2'} "
                  f"({res['detail']})")
        else:
            key = file_packet([cap], dry_run=dry_run)
            packeted.append(key)
            print(f"orphan packet for capture #{cap['id']} "
                  f"-> {key}")
    print(f"orphan pass: {len(orphans)} found, "
          f"{len(filed)} filed, {len(packeted)} packeted")
    if orphans and not dry_run:
        c = pm_core.conn()
        cur = c.cursor()
        pm_core.decide(
            cur, "scatter-clerk",
            f"Orphan pass healed {len(orphans)} capture(s) the "
            f"reap classify leg had marked wf3-kept without a "
            f"filing: {len(filed)} filed to their knowledge "
            f"homes, {len(packeted)} packeted for the board.",
            origin="system")
        c.commit()
        c.close()
    return filed, packeted


# ---------------------------------------------------------- front gate
# FRONT GATE (Brian's ruling, 2026-12-03 20:57-21:00 CST: "solve
# these problems on the front end... in the code that exists right
# now"). Every arriving capture is asked three cheap questions
# BEFORE it can become judgment work:
#   1. COPY?    identical body to an earlier capture -> linked as
#               a duplicate; no new work is created.
#   2. SETTLED? the title itself declares a Brian ruling -> the
#               item is a RECORD of a decision: it files as
#               knowledge (WF3), never as a board packet.
#   3. STREAM?  news / daily stats / the system's own operational
#               chatter -> the capture row is the record; no
#               packet, no document.
# What passes all three proceeds through classify() exactly as
# before. Gate dispositions are terminal at creation and are
# registered in the loop registry (verdict-duplicate,
# verdict-stream-filed) per the Loose-Ends Law.

_SETTLED_RX = re.compile(
    r"(\bRULED\b|Brian ruled|Name settled|\bsettled:)", re.I)
_STREAM_PREFIXES = ("Miniflux:", "[agent-cycle:", "HOURLY ORDER",
                    "FIRST NEXT")
_STREAM_SUBSTR = ("daily stats",)


def _body_key(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _gate_pg(sql, params=(), fetch=False):
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(sql, params)
    out = cur.fetchone() if fetch else None
    c.commit()
    c.close()
    return out[0] if out else None


def _earlier_identical(cap, batch_keys):
    """Capture id of an earlier identical-body capture, or None.
    batch_keys maps body-key -> capture id for caps already seen
    in this sweep (in-memory copies included)."""
    key = _body_key(cap.get("raw_text") or cap.get("raw"))
    if not key or len(key) < 40:
        return None
    if key in batch_keys:
        return batch_keys[key]
    if not cap.get("id"):
        return None
    return _gate_pg(
        "SELECT id FROM atlas.scattered_captures WHERE id < %s "
        "AND md5(lower(regexp_replace(raw_text, '\\s+', ' ', "
        "'g'))) = md5(%s) ORDER BY id LIMIT 1",
        (cap["id"], key), fetch=True)


# Near-copy stage (Brian approved 2026-12-03 21:10, after the
# external look: exact hashing alone catches ~0% of edited
# copies; the industry pattern is fingerprint -> shortlist ->
# verify). MinHash over word 5-shingles, 64 permutations,
# deterministic seed; candidates at estimated overlap >= 0.65
# are verified with the true shingle overlap; >= 0.80 verified
# is a duplicate. Thresholds calibrated on this system's real
# pairs 2026-12-03: true copies 0.89-1.00, everything else 0.0.
_shingles = sbos_common.fp_shingles
_minhash = sbos_common.fp_minhash
_sig_est = sbos_common.fp_sig_est
_true_jaccard = sbos_common.fp_true_jaccard
FUZZY_MIN_SHINGLES = sbos_common.FP_MIN_SHINGLES
FUZZY_EST = sbos_common.FP_EST
FUZZY_VERIFY = sbos_common.FP_VERIFY


def load_sig_index(before_id=None):
    sql = ("SELECT capture_id, sig FROM "
           "successbrian_os.capture_fingerprints")
    params = ()
    if before_id:
        sql += " WHERE capture_id < %s"
        params = (before_id,)
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute(sql, params)
    rows = [(r[0], list(r[1])) for r in cur.fetchall()]
    c.close()
    return rows


def store_signature(capture_id, sig, n_shingles):
    if sig is None or not capture_id:
        return
    _gate_pg(
        "INSERT INTO successbrian_os.capture_fingerprints "
        "(capture_id, sig, n_shingles) VALUES (%s,%s,%s) "
        "ON CONFLICT (capture_id) DO NOTHING",
        (capture_id, sig, n_shingles))


def _fuzzy_duplicate(cap, sig_index):
    """(earlier_id, verified_score) or None."""
    body = cap.get("raw_text") or cap.get("raw") or ""
    sig, _n = _minhash(body)
    if sig is None:
        return None
    best = None
    for cid, osig in sig_index:
        if cap.get("id") and cid >= cap["id"]:
            continue
        est = _sig_est(sig, osig)
        if est >= FUZZY_EST and (best is None or est > best[1]):
            best = (cid, est)
    if best is None:
        return None
    row = _gate_pg(
        "SELECT raw_text FROM atlas.scattered_captures "
        "WHERE id=%s", (best[0],), fetch=True)
    if row is None:
        return None
    score = _true_jaccard(body, row)
    if score >= FUZZY_VERIFY:
        return (best[0], round(score, 2))
    return None


# Fourth question (Brian's ruling, 2026-12-03 22:19): "is this
# the system reporting on itself - and whose is it?" A machine
# item that reports a PROBLEM about the system itself is WORK
# for its owner, not a board packet: it routes to the owner's
# surface (Lyra's table, via pulse) and never enters the board
# stream. Pure-information system reports still file as records
# (the stream disposition below). External sources are never
# self-reports. No owner match -> not owned; normal flow.
_PROBLEM_RX = re.compile(
    r"(failing|failed|failure|error|held|blocked|did_not_work|"
    r"overdue)", re.I)


def _owned_owner(cap):
    title = cap.get("title") or ""
    if title.startswith("Miniflux:"):
        return None
    if "Ruling-audit flag:" in title:
        return "ruling-audit"
    if title.startswith("DECIDER ESCALATION"):
        return "decider"
    if title.startswith("PUBLIC PUSH HELD"):
        return "publisher"
    if (re.search(r"\bQA\b", title)
            or "selftest" in title.lower()) \
            and _PROBLEM_RX.search(title):
        return "qa-watch"
    m = re.match(r"\[agent-cycle:([a-z0-9_-]+)\]", title)
    if m and _PROBLEM_RX.search(title):
        return f"agent-cycle-{m.group(1)}"
    if title.startswith("Spencer cycle:") \
            and _PROBLEM_RX.search(title):
        return "spencer-cycle"
    return None


def front_gate(cap, batch_keys, sig_index=None):
    """-> (kind, detail) or None. kind in duplicate/settled/stream.
    Order: exact copy (certain) -> settled title -> stream title
    -> near-copy fingerprint (survivors only, so same-template
    stream items never reach the fuzzy stage)."""
    title = cap.get("title") or ""
    dup = _earlier_identical(cap, batch_keys)
    if dup is not None:
        return ("duplicate", f"identical body to capture #{dup}")
    if _SETTLED_RX.search(title):
        return ("settled", "title declares a Brian ruling")
    owner = _owned_owner(cap)
    if owner is not None:
        return ("owned", owner)
    if title.startswith(_STREAM_PREFIXES) or any(
            x in title.lower() for x in _STREAM_SUBSTR):
        return ("stream", "stream/system item - capture is the "
                          "record")
    if sig_index is not None:
        fz = _fuzzy_duplicate(cap, sig_index)
        if fz is not None:
            return ("duplicate",
                    f"near-copy of capture #{fz[0]} "
                    f"(verified overlap {fz[1]})")
    return None


def apply_gate(cap, verdict, dry_run=False):
    kind, detail = verdict
    if kind == "settled":
        return "wf3"
    if dry_run:
        return kind
    if kind == "owned":
        owner = detail
        sbos_common.pulse(
            f"front-gate:{owner}",
            f"System self-report routed as work to {owner}: "
            f"capture #{cap['id']} "
            f"{(cap.get('title') or '')[:120]}",
            {"capture_id": cap["id"], "owner": owner,
             "via": "front-gate"})
        _gate_pg(
            "UPDATE atlas.scattered_captures SET status='triaged', "
            "recommendation='owned-work', ruling_why=%s, "
            "triaged_at=now() WHERE id=%s",
            (f"FRONT-GATE: system self-report routed as work to "
             f"owner '{owner}' via Lyra's table", cap["id"]))
        return kind
    _gate_pg(
        "UPDATE atlas.scattered_captures SET status='triaged', "
        "recommendation=%s, ruling_why=%s, triaged_at=now() "
        "WHERE id=%s",
        ("duplicate" if kind == "duplicate" else "stream-filed",
         f"FRONT-GATE: {detail}", cap["id"]))
    return kind


def gate_selftest():
    failures = 0

    def check(label, cap, batch, expected):
        nonlocal failures
        got = front_gate(cap, batch)
        kind = got[0] if got else None
        ok = kind == expected
        failures += 0 if ok else 1
        print(f"GATE {label}: {kind} (expected {expected}) "
              f"{'PASS' if ok else 'FAIL'}")

    body = ("The crossover draft opens with the county fair "
            "call and ends on the shared radio scene, take two.")
    batch = {_body_key(body): 111}
    check("copy-in-batch",
          {"id": 222, "title": "Substack draft", "raw_text": body},
          batch, "duplicate")
    check("settled-title",
          {"id": 223, "title": "RULED - every monthly goal should "
                              "be verified monthly (Brian)",
           "raw_text": "A short record of the ruling itself."},
          {}, "settled")
    check("news-stream",
          {"id": 224, "title": "Miniflux: Bitcoin holders have "
                              "received eCash",
           "raw_text": "Feed article body, long enough to test."},
          {}, "stream")
    check("daily-stats-stream",
          {"id": 225, "title": "DUOL daily stats 2026-11-09",
           "raw_text": "Numbers for the day, as recorded here."},
          {}, "stream")
    check("system-chatter-stream",
          {"id": 226, "title": "HOURLY ORDER 2026-11-08 19:00 - "
                              "priority resort",
           "raw_text": "The system's own order to itself, again."},
          {}, "stream")
    check("real-idea-passes",
          {"id": 227, "title": "Idea: a quieter routine for the "
                              "fleet room",
           "raw_text": "A passing thought worth a decision."},
          {}, None)
    check("real-decision-passes",
          {"id": 228, "title": "Should we buy the second M40 "
                              "at $115?",
           "raw_text": "A genuine either/or for the board."},
          {}, None)
    base = (" ".join(
        f"word{i} token{i} item{i} detail{i}" for i in range(40)))
    edited = base.replace("word7", "changed7").replace(
        "word23", "altered23") + " one appended closing sentence"
    other = (" ".join(
        f"gpu{i} price{i} listing{i} seller{i}" for i in range(40)))
    sig_b, _n_b = _minhash(base)
    sig_e, _n_e = _minhash(edited)
    est = _sig_est(sig_e, sig_b)
    ver = _true_jaccard(edited, base)
    ok = est >= FUZZY_EST and ver >= FUZZY_VERIFY
    failures += 0 if ok else 1
    print(f"GATE fuzzy-scores: est {est:.2f} verified {ver:.2f} "
          f"(need >={FUZZY_EST}/{FUZZY_VERIFY}) "
          f"{'PASS' if ok else 'FAIL'}")
    real_pg = _gate_pg
    try:
        globals()["_gate_pg"] = (
            lambda sql, params=(), fetch=False:
            None if "md5" in sql else base)
        got = front_gate({"id": 99999901,
                          "title": "A field report on the fleet",
                          "raw_text": edited}, {},
                         sig_index=[(900001, sig_b)])
        kind = got[0] if got else None
        ok = kind == "duplicate"
        failures += 0 if ok else 1
        print(f"GATE edited-copy-with-index: {kind} "
              f"(expected duplicate) {'PASS' if ok else 'FAIL'} "
              f"[{got[1] if got else ''}]")
        got = front_gate({"id": 99999902,
                          "title": "A different report on prices",
                          "raw_text": other}, {},
                         sig_index=[(900001, sig_b)])
        kind = got[0] if got else None
        ok = kind is None
        failures += 0 if ok else 1
        print(f"GATE same-topic-different-text: {kind} "
              f"(expected None) {'PASS' if ok else 'FAIL'}")
    finally:
        globals()["_gate_pg"] = real_pg
    check("qa-failure-owned",
          {"id": 230, "title": "[agent-cycle:ceo] 131 QA checks "
                              "failing",
           "raw_text": "The hourly QA summary, failing checks."},
          {}, "owned")
    check("audit-flag-owned",
          {"id": 231, "title": "Ruling-audit flag: P40 FLIP LOGIC",
           "raw_text": "A flag raised by the ruling audit loop."},
          {}, "owned")
    check("escalation-owned",
          {"id": 232, "title": "DECIDER ESCALATION: package #289 "
                              "could not reach agreement",
           "raw_text": "The decider could not settle this one."},
          {}, "owned")
    check("routine-cycle-report-stream",
          {"id": 233, "title": "[agent-cycle:altair] routine "
                              "cycle report: all checks passed",
           "raw_text": "A routine all-clear cycle report body."},
          {}, "stream")
    check("news-about-qa-not-owned",
          {"id": 234, "title": "Miniflux: QA industry roundup - "
                              "checks failing at startups",
           "raw_text": "External news about other companies."},
          {}, "stream")
    print("GATE_" + ("FAILED" if failures else "OK"))
    return 1 if failures else 0


def run(dry_run=False):
    rechecks = send_due_rechecks(dry_run=dry_run)
    process_orphans(dry_run=dry_run)
    state = load_state()
    caps = fetch_new(state["last_capture_id"])
    if not caps:
        print("scatter clerk: no new raw captures")
        return [], [], rechecks
    batch_keys = {}
    sig_index = load_sig_index()
    gated = []
    survivors = []
    for cap in caps:
        verdict = front_gate(cap, batch_keys, sig_index)
        _sig, _nsh = _minhash(cap.get("raw") or "")
        if not dry_run:
            store_signature(cap.get("id"), _sig, _nsh)
        if _sig is not None and cap.get("id"):
            sig_index.append((cap["id"], _sig))
        key = _body_key(cap.get("raw_text") or cap.get("raw"))
        if key and cap.get("id"):
            batch_keys.setdefault(key, cap["id"])
        if verdict is None:
            survivors.append(cap)
            continue
        outcome = apply_gate(cap, verdict, dry_run=dry_run)
        gated.append((cap["id"], verdict[0], verdict[1]))
        print(f"gate {verdict[0]} capture #{cap['id']} "
              f"({verdict[1]})")
        if outcome == "wf3":
            cap["_sort"] = ("wf3", [f"front-gate: {verdict[1]}"])
            survivors.append(cap)
    caps = survivors
    for cap in caps:
        if "_sort" not in cap:
            cap["_sort"] = classify(cap)
    wf3_caps = [c for c in caps if c["_sort"][0] == "wf3"]
    board_caps = [c for c in caps if c["_sort"][0] != "wf3"]
    wf3_results = []
    for cap in wf3_caps:
        res = file_wf3(cap, dry_run=dry_run, sort_info=cap["_sort"])
        wf3_results.append(res)
        print(f"wf3 {res['outcome']} capture #{res['id']} -> "
              f"{res['workspace'] or 'wf2'} ({res['detail']}) "
              f"[clerk sort: {'; '.join(cap['_sort'][1])}]")
    groups = group(board_caps)
    keys = []
    for g in groups:
        keys.append(file_packet(g, dry_run=dry_run))
        print(f"packet for captures {[m['id'] for m in g]} -> {keys[-1]}")
    # COMPETITIVE ADDITIVE COPY (Brian, 2026-12-07): a
    # board-routed capture that the competitive check scopes
    # to SuccessBrian OS still lands a copy in the competitor
    # body — additive, never replacing its packet route. A
    # copy failure is printed, never fatal: the packet is
    # already filed and the copy can be re-run directed.
    for cap in board_caps:
        _comp = cap.get("_competitive")
        if _comp and _comp.get("scope") == "sbos":
            try:
                _cres = file_competitive_copy(
                    cap, dry_run=dry_run)
                print(f"competitive copy capture #{cap['id']} "
                      f"-> {_cres['outcome']} "
                      f"({_cres['detail']})")
            except Exception as e:
                print(f"competitive copy capture #{cap['id']} "
                      f"failed: {type(e).__name__}: {e} — "
                      f"board packet already filed; copy not "
                      f"forced")
    if not dry_run:
        # Cycle #1695: when every fetched capture gates out
        # (duplicate/stream/owned), survivors is empty and the
        # bare max() raised ValueError, crashing the hourly sweep
        # before the watermark, the hourly report and the run
        # decisions. Gated captures are terminal dispositions
        # (already marked triaged by apply_gate), so the watermark
        # advances over ALL fetched captures, gated included.
        seen_ids = [m["id"] for m in caps] + [cid for cid, _, _ in gated]
        if seen_ids:
            state["last_capture_id"] = max(seen_ids)
        save_state(state)
        c = pm_core.conn()
        cur = c.cursor()
        if rechecks:
            pm_core.decide(
                cur, "scatter-clerk",
                f"Workflow #3 shelf-life: {len(rechecks)} expired "
                f"intel filing(s) sent to Altair for recheck: "
                f"{', '.join(rechecks)}",
                origin="system")
        if keys:
            pm_core.decide(
                cur, "scatter-clerk",
                f"Scatter clerk packeted {len(board_caps)} new "
                f"capture(s) into {len(keys)} board packet(s): "
                f"{', '.join(keys)}",
                origin="system")
        if gated:
            pm_core.decide(
                cur, "scatter-clerk",
                f"Front gate dispositioned {len(gated)} capture(s) "
                f"before judgment: "
                f"{', '.join('#%d %s' % (i, k) for i, k, _d in gated)}",
                origin="system")
        if wf3_results:
            kept = [r for r in wf3_results if r["outcome"] == "kept"]
            kicked = [r for r in wf3_results
                      if r["outcome"] == "kicked"]
            pm_core.decide(
                cur, "scatter-clerk",
                f"Workflow #3 filed {len(kept)} intel capture(s) to "
                f"their knowledge homes "
                f"({', '.join('#%d->%s (%s, valid until %s)' % (r['id'], r['workspace'], r.get('kind', '?'), r.get('valid_until', '?')) for r in kept) or 'none'}); "
                f"{len(kicked)} kicked to Workflow #2 "
                f"({', '.join('#%d' % r['id'] for r in kicked) or 'none'})",
                origin="system")
        c.commit()
        c.close()
    return keys, wf3_results, rechecks


def blog_selftest():
    """Blog-awareness test path (WS3, 2026-10-29): three IN-MEMORY
    sample captures through classify() only. Nothing is packeted,
    filed, or written — the live sweep never sees these (they have
    no capture ids and run() is never called). Prints each sample's
    route + the clerk's explained reasons verbatim, then
    BLOG_AWARE_OK when all three sort as expected."""
    samples = [
        ("tier1-resolves-open-item", {
            "id": None,
            "title": "ContactFlowCRM blog: pp05 capture item resolved",
            "context": ("The capture door for the ContactFlowCRM blog "
                        "was recorded present today, which resolves "
                        "the open pp05 capture planning item."),
            "raw": "Short working note, not a filed result.",
        }, "board", "contactflowcrm-blog"),
        ("held-blog-discovery-no-change", {
            "id": None,
            "title": "INTEL — CryptoStreemz skin observation",
            "context": ("checked 2026-10-29; source "
                        "https://example.invalid/cryptostreemz-skin-note"),
            "raw": ("Observation from a public page about the "
                    "CryptoStreemz challenge skin: the page still "
                    "describes the skin in general terms, gives no "
                    "composition details, states no price, and says "
                    "nothing about availability. The observation is "
                    "recorded here in full so the ecosystem holds "
                    "what the page showed on the checked date: a "
                    "skin name, a challenge framing, and marketing "
                    "language aimed at crypto-interested readers. "
                    "Nothing in the page changes any state on our "
                    "record; it is a snapshot of what was publicly "
                    "visible, kept for later comparison when a "
                    "fresh check is made against the same source."),
        }, "wf3", "cryptostreemz"),
        ("non-blog-control", {
            "id": None,
            "title": "Idea: a quieter morning routine for the fleet room",
            "context": "A passing thought, filed for the board to look at.",
            "raw": "Short note.",
        }, "board", None),
    ]
    contexts = load_blog_contexts()
    failures = 0
    for label, cap, expected_route, expected_slug in samples:
        probe = dict(cap)
        route, reasons = classify(probe, contexts=contexts)
        ctx_slug = (probe.get("_blog_context") or {}).get("slug")
        ok = route == expected_route and ctx_slug == expected_slug
        failures += 0 if ok else 1
        print(f"SAMPLE {label}: route={route} "
              f"(expected {expected_route}) blog={ctx_slug} "
              f"(expected {expected_slug}) "
              f"{'PASS' if ok else 'FAIL'}")
        for r in reasons:
            print(f"  reason: {r}")
    imp_probes = [
        ("improvement-ask-detected", {
            "id": None,
            "title": "Brian: I want the ecosystem to tell me",
            "context": ("Brian said the ecosystem needs to tell him "
                        "what to purchase and when - that is "
                        "DealsDesk's job to build."),
            "raw": "Short note.",
        }, True),
        ("plain-note-not-an-ask", {
            "id": None,
            "title": "A quiet observation about the garden",
            "context": "Nothing about the system at all.",
            "raw": "Short note.",
        }, False),
    ]
    for label, cap, expected in imp_probes:
        probe = dict(cap)
        classify(probe, contexts=contexts)
        got = probe.get("_improvement") is not None
        ok = got == expected
        failures += 0 if ok else 1
        print(f"SAMPLE {label}: improvement={got} "
              f"(expected {expected}) {'PASS' if ok else 'FAIL'}")
    print("BLOG_AWARE_" + ("FAILED" if failures else "OK"))
    return 1 if failures else 0


def price_body_selftest():
    """Body price-scan test path (capture #1138 follow-up,
    2026-11-10): IN-MEMORY sample captures through
    assess_shelf_life() and classify(). Nothing is filed or
    written. The October-style case (plain title, priced body)
    must come out price; the prose-money control must stay
    reference; producer-tagged titles keep their declared kind.
    Prints PRICE_BODY_SELFTEST_OK when all pass."""
    samples = [
        ("october-amd-plain-title-priced-body", {
            "id": None,
            "title": "AMD daily arc \u2014 October check",
            "context": ("checked 2026-10-30; source "
                        "https://example.invalid/amd-daily"),
            "raw": ("Daily arc notes for the AMD position watch. "
                    "The shares moved with the broader chip "
                    "complex through the session and AMD closed "
                    "at $404.40 on Thursday, the low print of "
                    "the week after the datacenter headlines. "
                    "Volume ran heavier than the prior five "
                    "sessions and the name remains on the watch "
                    "list for the next scheduled check, with the "
                    "arc recorded here in full so the trend "
                    "shelf holds the observation beside the "
                    "earlier prints from this month and last."),
        }, "price", "market verb at an amount"),
        ("price-verb-in-body", {
            "id": None,
            "title": "Mini PC check",
            "context": "",
            "raw": ("The GMKtec EVO-X1 costs $1,149.99 at the "
                    "store this week, same shelf position as "
                    "the last check."),
        }, "price", "amount after a price verb"),
        ("per-unit-in-body", {
            "id": None,
            "title": "V100 watch",
            "context": "",
            "raw": ("The V100 32GB sits at $28.12/GB this week "
                    "on the tracker, unchanged from the prior "
                    "reading."),
        }, "price", "amount per unit"),
        ("prose-money-control", {
            "id": None,
            "title": "Build notes and budget talk",
            "context": "",
            "raw": ("Notes from the evening: the hardware "
                    "budget is $500 for the month, the "
                    "fundraiser raised $2 million last year, "
                    "and he saved $300 on the electric bill "
                    "over the summer. Nothing here was bought "
                    "or quoted; it is household arithmetic "
                    "recorded for context."),
        }, "reference", None),
        ("title-price-regression", {
            "id": None,
            "title": "PRICE: Core 4 EPYC 7252 $47.95",
            "context": "",
            "raw": "Short filed note.",
        }, "price", None),
        ("video-title-keeps-kind", {
            "id": None,
            "title": "VIDEO: a local AI episode",
            "context": "",
            "raw": ("In passing he mentions a server that "
                    "costs $2,700 to build, one line in an "
                    "hour of talk about local models."),
        }, "video", None),
        ("declared-figures-not-prices", {
            "id": None,
            "title": "BAAJA costs tally — $35B in grid figures",
            "context": ("Filed by Muse (chat INTEL dump). "
                        "FIGURES-NOT-PRICES: producer-declared "
                        "reference intel."),
            "raw": ("The bill's costs; one provision cited as "
                    "~$35B over ten years, and the debate "
                    "around it ran for weeks in Washington."),
        }, "reference", "producer-declared"),
        ("scale-guard-body", {
            "id": None,
            "title": "Settlement coverage, evening check",
            "context": "",
            "raw": ("The settlement closed at $2.5B after the "
                    "hearing, and the coverage moved on to "
                    "other news of the day in Washington and "
                    "beyond the beltway press pool."),
        }, "reference", None),
        ("title-figure-guard", {
            "id": None,
            "title": "Megaspeed's $800M chip sales to Nvidia",
            "context": "",
            "raw": "Short filed note on the reporting.",
        }, "reference", None),
        ("title-price-1834-control", {
            "id": None,
            "title": "Rack server quoted at $1.4M for the build",
            "context": "",
            "raw": "Short filed note.",
        }, "price", None),
    ]
    failures = 0
    for label, cap, expected_kind, expected_pattern in samples:
        kind, days, basis = assess_shelf_life(cap)
        ok = kind == expected_kind
        if expected_pattern:
            ok = ok and expected_pattern in basis
        if label == "title-price-regression":
            ok = ok and "capture body" not in basis
        failures += 0 if ok else 1
        print(f"SAMPLE {label}: kind={kind} "
              f"(expected {expected_kind}) "
              f"{'PASS' if ok else 'FAIL'}")
        print(f"  basis: {basis}")
        if label in ("october-amd-plain-title-priced-body",
                     "prose-money-control"):
            probe = dict(cap)
            _route, reasons = classify(probe)
            has = any("price pattern" in r for r in reasons)
            want = label.startswith("october")
            ok2 = has == want
            failures += 0 if ok2 else 1
            print(f"  classify price-pattern reason: {has} "
                  f"(expected {want}) "
                  f"{'PASS' if ok2 else 'FAIL'}")
    print("PRICE_BODY_SELFTEST_" + ("FAILED" if failures else "OK"))
    return 1 if failures else 0

# LOOSE-ENDS LAW (Brian, 2026-12-02: build the system that
# makes sure unfinished ends don't get created): an end doesn't
# get created unless its ending is created with it. Every open
# loop in the clerk's world registers here with an OWNER (who
# finishes it), a DONE-DEFINITION (what finished looks like),
# and an AGE BUDGET (how long an item may sit before the loop
# is flagged). The auditor (run_loop_audit, surfaced as
# `clerk.py loose-ends` and a line in `clerk.py status`) counts
# every registered loop, ages its oldest item, and flags
# over-budget loops — so a stack announces itself the week it
# starts instead of surfacing in a dig months later. The
# auditor also detects UNREGISTERED verdicts: any
# recommendation value present in the capture stream with no
# registry row is reported as a loose end by definition —
# a verdict with no named executor.
LOOP_REGISTRY_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.loop_registry (
    loop_key text PRIMARY KEY,
    title text NOT NULL,
    owner text NOT NULL,
    done_definition text NOT NULL,
    age_budget_days integer NOT NULL,
    count_sql text NOT NULL,
    oldest_sql text NOT NULL,
    enabled boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now()
)"""
LOOP_AUDIT_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.loop_audit_runs (
    id bigserial PRIMARY KEY,
    run_at timestamptz NOT NULL DEFAULT now(),
    loop_key text NOT NULL,
    open_count integer NOT NULL,
    oldest_age_days numeric,
    over_budget boolean NOT NULL
)"""

_V = ("FROM atlas.scattered_captures WHERE status='triaged' "
      "AND recommendation=")
LOOPS = [
    ("board-packets-queued", "Board packets awaiting judgment",
     "board stage2 + decider loop",
     "packet status leaves 'queued'", 14,
     "SELECT count(*) FROM atlas.nodes WHERE node_key LIKE "
     "'task:ssb-packet-%' AND status='queued'",
     "SELECT min(created_at) FROM atlas.nodes WHERE node_key "
     "LIKE 'task:ssb-packet-%' AND status='queued'"),
    ("decider-packages-open", "Decider packages undecided",
     "decider loop (Altair/Meghan)",
     "package status = 'decided'", 7,
     "SELECT count(*) FROM successbrian_os.decider_packages "
     "WHERE status <> 'decided'",
     "SELECT min(created_at) FROM "
     "successbrian_os.decider_packages WHERE status <> 'decided'"),
    ("decider-escalated", "Decider packages escalated, no landing",
     "Brian residue (grouped, via Spencer)",
     "escalation surfaced to Brian and ruled", 7,
     "SELECT count(*) FROM successbrian_os.decider_packages "
     "WHERE status = 'escalated'",
     "SELECT min(created_at) FROM "
     "successbrian_os.decider_packages WHERE status = 'escalated'"),
    ("verdict-discard-candidate", "Discard verdicts unexecuted",
     "verdict healing pass",
     "capture ruled: discarded or kept on purpose", 30,
     "SELECT count(*) " + _V + "'discard-candidate'",
     "SELECT min(triaged_at) " + _V + "'discard-candidate'"),
    ("verdict-promote-candidate", "Promote verdicts unexecuted",
     "passup lane + verdict healing pass",
     "capture promoted to a planning body or ruled", 30,
     "SELECT count(*) " + _V + "'promote-candidate'",
     "SELECT min(triaged_at) " + _V + "'promote-candidate'"),
    ("verdict-refine", "Refine verdicts unexecuted",
     "passup lane + verdict healing pass",
     "capture refined into a decider package or ruled", 30,
     "SELECT count(*) " + _V + "'refine'",
     "SELECT min(triaged_at) " + _V + "'refine'"),
    ("verdict-park", "Park verdicts not booked as parked",
     "clerk bookkeeping",
     "capture status set to 'parked' with a reason", 30,
     "SELECT count(*) " + _V + "'park'",
     "SELECT min(triaged_at) " + _V + "'park'"),
    ("verdict-wf3-kept-orphans", "WF3-kept verdicts unfiled",
     "clerk sweep orphan pass",
     "capture filed (WF3) or packeted", 1,
     "python:orphaned_kept_count",
     "SELECT min(triaged_at) " + _V + "'wf3-kept'"),
    ("unsorted-filings", "Filings sitting in the unsorted tray",
     "tray loop (Monday resort)",
     "filing homed to a determined workspace or ruled", 30,
     "SELECT count(*) FROM successbrian_os.wf3_filings WHERE "
     "workspace_slug='unsorted' AND superseded_by IS NULL AND "
     "archived_at IS NULL",
     "SELECT min(filed_at) FROM successbrian_os.wf3_filings "
     "WHERE workspace_slug='unsorted' AND superseded_by IS NULL "
     "AND archived_at IS NULL"),
    ("price-rows-expired", "Price rows past their shelf life",
     "recheck lane",
     "price re-checked (fresh row) or retired", 7,
     "SELECT count(*) FROM successbrian_os.price_intel WHERE "
     "valid_until < now()",
     "SELECT min(valid_until) FROM successbrian_os.price_intel "
     "WHERE valid_until < now()"),
    ("filings-expired-unrechecked",
     "Expired filings with no recheck requested",
     "clerk sweep recheck pass",
     "recheck requested (resurfaces to Altair)", 1,
     "SELECT count(*) FROM successbrian_os.wf3_filings WHERE "
     "valid_until < now() AND recheck_requested_at IS NULL AND "
     "superseded_by IS NULL AND archived_at IS NULL",
     "SELECT min(valid_until) FROM successbrian_os.wf3_filings "
     "WHERE valid_until < now() AND recheck_requested_at IS "
     "NULL AND superseded_by IS NULL AND archived_at IS NULL"),
]


def seed_loop_registry(cur):
    cur.execute(LOOP_REGISTRY_DDL)
    cur.execute(LOOP_AUDIT_DDL)
    for row in LOOPS:
        cur.execute(
            "INSERT INTO successbrian_os.loop_registry "
            "(loop_key, title, owner, done_definition, "
            "age_budget_days, count_sql, oldest_sql) VALUES "
            "(%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (loop_key) "
            "DO NOTHING", row)


def run_loop_audit(record=True):
    """Count every registered loop, age its oldest item, flag
    the over-budget ones, and detect unregistered verdicts.
    Returns (lines, results) and prints the lines."""
    from datetime import datetime as _dt, timezone as _tz
    c = pm_core.conn()
    cur = c.cursor()
    seed_loop_registry(cur)
    c.commit()
    cur.execute(
        "SELECT loop_key, title, owner, age_budget_days, "
        "count_sql, oldest_sql FROM successbrian_os.loop_registry "
        "WHERE enabled ORDER BY loop_key")
    loops = cur.fetchall()
    now = _dt.now(_tz.utc)
    lines, results = [], []
    for key, title, owner, budget, count_sql, oldest_sql in loops:
        if count_sql.startswith("python:"):
            n = orphaned_kept_count()
        else:
            cur.execute(count_sql)
            n = cur.fetchone()[0]
        age = None
        if n:
            cur.execute(oldest_sql)
            row = cur.fetchone()
            if row and row[0] is not None:
                age = round((now - row[0]).total_seconds()
                            / 86400.0, 1)
        over = bool(n) and (age is not None and age > budget)
        results.append({"loop": key, "open": n, "age_days": age,
                        "budget": budget, "over": over})
        lines.append(
            f"{key}: open={n} oldest={age}d "
            f"budget={budget}d {'OVER' if over else 'ok'} "
            f"(owner: {owner})")
        if record:
            cur.execute(
                "INSERT INTO successbrian_os.loop_audit_runs "
                "(loop_key, open_count, oldest_age_days, "
                "over_budget) VALUES (%s,%s,%s,%s)",
                (key, n, age, over))
    cur.execute(
        "SELECT DISTINCT recommendation FROM "
        "atlas.scattered_captures WHERE recommendation IS NOT "
        "NULL AND recommendation <> ''")
    seen = {r[0] for r in cur.fetchall()}
    registered = {"discard-candidate", "promote-candidate",
                  "refine", "park", "wf3-kept"}
    for rec in sorted(seen - registered):
        cur.execute(
            "SELECT count(*) FROM atlas.scattered_captures "
            "WHERE recommendation=%s AND status='triaged'",
            (rec,))
        n = cur.fetchone()[0]
        results.append({"loop": f"UNREGISTERED:{rec}", "open": n,
                        "age_days": None, "budget": 0, "over": True})
        lines.append(
            f"UNREGISTERED verdict '{rec}': open={n} — a "
            f"verdict with no registered executor (owner: NONE)")
        if record:
            cur.execute(
                "INSERT INTO successbrian_os.loop_audit_runs "
                "(loop_key, open_count, oldest_age_days, "
                "over_budget) VALUES (%s,%s,%s,%s)",
                (f"UNREGISTERED:{rec}", n, None, True))
    if record:
        c.commit()
    c.close()
    for line in lines:
        print(line)
    return lines, results


def main(argv=None):
    argv = argv or sys.argv
    if "--blog-selftest" in argv:
        return blog_selftest()
    if "--price-body-selftest" in argv:
        return price_body_selftest()
    if "--ai-thinking-selftest" in argv:
        return ai_thinking_selftest()
    if "--held-list-selftest" in argv:
        return held_list_selftest()
    if "--competitive-selftest" in argv:
        return competitive_selftest()
    if "--ai-thinking-backfill" in argv:
        limit = 200
        if "--limit" in argv:
            limit = int(argv[argv.index("--limit") + 1])
        return ai_thinking_backfill(
            limit=limit, dry_run="--dry-run" in argv)
    dry = "--dry-run" in argv
    run(dry_run=dry)
    return 0


if len(sys.argv) > 1 and sys.argv[1] == "--gate-selftest":
    sys.exit(gate_selftest())

if __name__ == "__main__":
    sys.exit(main())
