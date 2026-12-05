#!/usr/bin/env python3
"""Discussion Chew Worker - Einstein pre-chews Brian's held discussion tasks.

Brian (2026-12-05 12:48 CST): "it's nice if reap 150b can chew through
when it can." The ecosystem-future-planning project carries discussion
tasks (pm_steps kind='discussion', status='held_brian') that gate the
project until Brian discusses and plans each one. This worker sends
each task to Einstein (REAP 150B on gamma) as standard feeder packets
at FILLER bus priority (2) - chewing never competes with chat
(30/20/10), intake/clerk (5), project work (4), or upkeep (3). Replies
land in successbrian_os.outbox as inference_result rows (the proven
road back: verdict_applier.py and knowledge_return.py consume the
same rows).

TWO-PASS DISPOSITION (Brian's quality correction, 2026-12-05 13:11
CST: "i want real excellent outstanding answers. not just a
'completion'"). Completion is plumbing; excellence is the product.
Pass 1 DRAFTS the disposition. Pass 2 is a DEEPEN packet: Einstein
receives its own draft plus the record material and must attack it -
what is shallow, what is asserted without record support, what is
missing, where the recommendation is weak - then rewrite it
deepened. The DEEPENED version is written back to the task record as
einstein_prepared; the draft stays on the record as einstein_draft,
marked as draft. If the deepen pass fails, the draft stands as the
prepared disposition, labeled deepened=false - never silently
upgraded. Items prepared under packet v1/v2 (single-pass) are
re-chewed through the two-pass pattern once.

PACKET STANDARD (Brian's quality bar, 2026-12-05 13:09 CST: "let's
assemble extremely good packets" - at the 500-token ceiling,
selection IS the quality):
  1. The exact question, in the task's own terms - one topic.
  2. Decisive record material, SELECTED not dumped: verbatim
     fragments with their ids/dates - never summaries of summaries.
  3. The standing constraints that genuinely bear on this topic,
     stated as constraints, so the disposition cannot recommend
     what a ruling already forbids.
  4. A precise ask (settled with citations / genuinely open /
     recommended disposition) plus, if residue remains, ONE
     narrowed question for Brian, context attached.
  5. A clean return shape: SETTLED / OPEN / RECOMMENDATION /
     RESIDUE QUESTION as labeled fields, parsed back into distinct
     payload fields without re-interpreting prose.
The 500-token completion ceiling is a RELIABILITY standard (proven
16/16, 2026-11-12); it is not treated as proof of answer quality.

HARD RULES:
  - Einstein PREPARES, never rules. This worker never changes a
    task's status; held_brian tasks close only by Brian's ruling
    write-back (decision_queue.py). Every disposition is labeled an
    Einstein-prepared draft wherever it lands.
  - Opportunistic: gamma busy or down means "not this cycle" - log
    one line, exit 0, no retry storm, no failure spam.
  - Scope: project ecosystem-future-planning discussion tasks only.

Modes: run | dry-run | status | selftest
Timer: discussion-chew.timer (systemd user, every 30 min - matches
the verdict_applier cadence; Einstein's passes take minutes on
gamma's runway, and filler priority means packets only run when
gamma is otherwise idle).
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import sbos_common as S  # noqa: E402

PROJECT_KEY = "ecosystem-future-planning"
SOURCE = "discussion-chew-worker"
BUS_PRIORITY = 2  # filler lane (Brian 2026-11-15): planning rounds, backlog passes
PACKET_VERSION = 3  # v3 = two-pass (draft -> deepen); v1/v2 single-pass get re-chewed
# PACKET ASSEMBLY is a replaceable module (Brian, 2026-12-05 13:22):
# the build_prompt / build_deepen_prompt / resolve_sources functions
# below implement the INTERIM assembly standard (the 13:09 quality
# bar). A deep dig is re-speccing packet assembly (multi-step Sonic +
# Morpheus assembly; the whole picture for Einstein; generous async
# windows) - when its standard lands
# (research_notes/reap-packet-deep-dig-20261205), drop it in here in
# place of these functions; the worker plumbing (dispatch / consume /
# write-back / timer) does not change.
ASSEMBLY_STANDARD = "interim-2026-12-05-quality-bar"
MAX_DISPATCH_PER_RUN = 3
STALE_DISPATCH_HOURS = 24   # dispatched, no reply in 24h -> treat as lost, re-chew
FAILED_RETRY_HOURS = 6      # failed pass -> quiet backoff before one re-chew
EXCERPT_BUDGET = 1500       # chars of record fragments per packet, whole-sentence cut

UNIVERSAL_CONSTRAINTS = [
    "Einstein prepares, Brian rules: this disposition is a draft. "
    "Anything only Brian can decide (rulings, money, outward "
    "actions) is never recommended as decided - it returns as the "
    "one residue question.",
    "Nothing in this item is decided or authorized yet; it was "
    "filed 2026-12-05 as planned talking.",
]

# Standing constraints that genuinely bear on each topic (keyed by the
# d-number in the step_key). Only what changes the answer is included.
TOPIC_CONSTRAINTS = {
    1: ["The only standing seats are Altair (Sr VP, daily talker) and "
        "Meghan (CEO). Specialists are profile TEMPLATES that spin up "
        "on demand, run their tasks, and die - never standing "
        "processes.",
        "ONE Oliabo specialist does everything Oliabo-specific; the "
        "retired oliabo-* city roster does not come back."],
    2: ["Agents stay thin; shared machinery is built once into "
        "SuccessBrian OS. Every process writes tasks (decompose, "
        "dispatch, integrate) instead of grinding inline.",
        "Specialists run on spun Sonic capacity, not on Altair's "
        "chat slot."],
    3: ["The two seats are the keepers; SuccessBrian OS is the "
        "front-end OS and any framework under a seat is an "
        "implementation detail. Meghan's only chat surface is "
        "Telegram."],
    4: ["Altair's direct chat interfaces are exactly TUI, RoadChat, "
        "and Telegram. Sonic-only: no fallback model lanes anywhere."],
    5: ["Brian's records live in the ecosystem's data stores "
        "(PostgreSQL, the second brain) - never in md files; details "
        "go into the second brain with a date."],
    6: ["Sonic-only, no fallbacks. Sonic is single-slot and currently "
        "swap-degraded; chat responsiveness is the design goal the "
        "memory lever serves."],
    7: ["Admin/recovery paths are not chat interfaces; nothing "
        "outward-facing gets loosened without Brian's explicit call."],
    8: ["Altair is the daily talker: no fix that takes his live "
        "operation down or risks his live state."],
    9: ["Running items are ruled by Brian one at a time, each "
        "presented with what it does in plain words. Enrichment is "
        "internal; reach-out needs Brian's approval."],
    10: ["Extract value, then delete. The names of deleted things "
         "are kept as design candidates. In the alpha repo, commits "
         "add exact paths only - never git add -A."],
    11: ["All agent skills live in ONE shared library "
         "(successbrian-os/agent-skills/). Sonic-only: DeepSeek "
         "cloud was removed by ruling (2026-12-04/05), Einstein "
         "(local REAP via Colibri) is not the cloud API."],
    12: ["The salvaged set is parked non-discoverable in the library; "
         "what becomes discoverable is Brian's curation call."],
    13: ["Sonic-only, no fallbacks anywhere. The daily cloud lanes "
         "(Groq, b.ai) exist in the system but are not wired as "
         "primaries or fallbacks."],
    14: ["Brian's comms constraints ban standalone filler "
         "acknowledgments, while the coded 'Ready.' ack is his own "
         "shipped design - flag the tension; do not resolve it."],
    15: ["RoadChat is private (it holds Brian's inbox), never a "
         "public face. The travel laptop is Brian's machine: the "
         "system prepares, Brian applies laptop-side changes."],
    16: ["Snappy law: every surface runs Sonic and every process "
         "writes tasks. Cron/system turns are not Brian intakes."],
    17: ["Mapping and enrichment are internal; NO outreach without "
         "Brian's explicit go. These leads were never contacted and "
         "a recommendation never contacts them."],
    18: ["Measuring words, not judging words - never 'cheap'; prices "
         "and comparisons are stated plainly."],
    19: ["A deleted profile's name on the candidate list is a "
         "candidate, not a revival. Recorded facts stand as "
         "recorded (225 buyers identified, zero ever contacted)."],
    20: ["Recorded goal figures are Brian's own record; a "
         "disposition treats them as his stated structure unless "
         "the record itself supersedes them."],
    21: ["The outbound email master switch is OFF and fail-closed. "
         "systeme.io is for already-engaged contacts only, never "
         "cold. No disposition may recommend a send."],
    22: ["Extract-value-then-delete already ran for these profiles; "
         "the bundles are the recovery record. The message stores "
         "and transcripts were SAMPLED, not exhausted - state that "
         "limit rather than treating the sample as the whole."],
    23: ["Candidate names carry forward for the roster design only; "
         "existing rulings (e.g. one Oliabo specialist) shape how a "
         "name may be used. Nothing deleted is restored."],
}

HEADER = (
    "You are Einstein, the deep-thinking seat of SuccessBrian OS. "
    "Prepare ONE held discussion item for Brian Lathe's ruling, "
    "working it against the record material below - reason only "
    "over what you are given, and cite the fragments you rely on."
)

DEEPEN_HEADER = (
    "You are Einstein, the deep-thinking seat of SuccessBrian OS. "
    "Below is YOUR OWN DRAFT disposition for one held discussion "
    "item, with the record material it was built from. Attack the "
    "draft before you rewrite it: what is shallow, what is asserted "
    "without record support, what is missing, where the "
    "recommendation is weak or violates a standing constraint. Cut "
    "what the record does not support, add what the record "
    "establishes and the draft missed, and sharpen the "
    "recommendation into the planning step Brian can act on. Then "
    "return the disposition REWRITTEN AND DEEPENED - not the draft "
    "with comments, the finished preparation."
)

RETURN_SHAPE = (
    "RETURN SHAPE - reply with exactly these four labeled fields, "
    "concise, the whole reply inside the token budget:\n"
    "SETTLED: what the record already establishes, with citations "
    "([SB id] or the named source)\n"
    "OPEN: what genuinely remains undecided\n"
    "RECOMMENDATION: the draft disposition you recommend, and the "
    "planning step that follows it\n"
    "RESIDUE QUESTION: ONE narrowed question for Brian, context "
    "attached - or NONE if the record settles the item"
)


def excerpt(text, max_chars):
    """Trim to <= max_chars at a sentence boundary when one exists."""
    s = " ".join((text or "").split())
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars]
    best = -1
    for end in (". ", "! ", "? "):
        best = max(best, cut.rfind(end))
    if best >= max_chars * 0.4:
        return cut[: best + 1]
    return cut


def load_tasks():
    return S.pg_rows(
        "SELECT id, step_key, title, payload FROM successbrian_os.pm_steps "
        "WHERE kind = 'discussion' AND status = 'held_brian' "
        "AND payload->>'project_key' = %s ORDER BY id",
        (PROJECT_KEY,))


def rowval(row, key, idx):
    return row[key] if isinstance(row, dict) else row[idx]


def as_task(row):
    p = rowval(row, "payload", 3)
    return {"id": rowval(row, "id", 0),
            "step_key": rowval(row, "step_key", 1),
            "title": rowval(row, "title", 2),
            "payload": json.loads(p) if isinstance(p, str) else p}


def topic_number(step_key):
    m = re.search(r"-d(\d+)-", step_key or "")
    return int(m.group(1)) if m else None


def constraints_for(step_key):
    out = list(UNIVERSAL_CONSTRAINTS)
    n = topic_number(step_key)
    if n in TOPIC_CONSTRAINTS:
        out += TOPIC_CONSTRAINTS[n]
    return out


def resolve_sources(payload):
    """(fragments, named): second-brain sources are fetched and the
    decisive fragment selected (whole-sentence cut, id + topic kept
    for citation); other sources are named, not dumped."""
    fragments, named = [], []
    budget = EXCERPT_BUDGET
    for src in payload.get("sources") or []:
        m = re.match(r"second_brain:(\d+)$", str(src).strip())
        if m and budget > 200:
            row = S.pg_one(
                "SELECT topic, content FROM altair.second_brain "
                "WHERE id = %s", (int(m.group(1)),))
            if row:
                take = excerpt(rowval(row, "content", 1), budget)
                fragments.append(
                    f'[SB {m.group(1)} - {rowval(row, "topic", 0)}] '
                    f'"{take}"')
                budget -= len(take)
            else:
                named.append(str(src))
        else:
            named.append(str(src))
    return fragments, named


def item_block(task, fragments, named):
    p = task["payload"]
    parts = []
    question = (p.get("needs_from_brian") or "").strip()
    parts.append(f"QUESTION HELD FOR BRIAN: {question or task['title']}")
    parts.append(f"ITEM (one topic): {task['title']}")
    parts.append(f"DETAIL: {p.get('item_text', '')}")
    if p.get("finish_condition"):
        parts.append(f"FINISH CONDITION: {p['finish_condition']}")
    parts += ["", "RECORD MATERIAL (selected verbatim fragments):"]
    parts += fragments if fragments else ["(none excerpted - the item "
                                          "detail above is the record)"]
    if named:
        parts.append("NAMED SOURCES (on record, not excerpted): "
                     + "; ".join(named))
    parts += ["", "STANDING CONSTRAINTS (your disposition must not "
              "violate these):"]
    parts += [f"- {c}" for c in constraints_for(task["step_key"])]
    return parts


def build_prompt(task):
    """Pass 1: the draft packet."""
    fragments, named = resolve_sources(task["payload"])
    parts = [HEADER, ""] + item_block(task, fragments, named)
    parts += ["", RETURN_SHAPE]
    return "\n".join(parts)


def build_deepen_prompt(task):
    """Pass 2: Einstein attacks its own draft against the record."""
    fragments, named = resolve_sources(task["payload"])
    draft = (task["payload"].get("einstein_draft") or {}).get("text", "")
    parts = [DEEPEN_HEADER, ""] + item_block(task, fragments, named)
    parts += ["", "YOUR DRAFT DISPOSITION (attack it, then rewrite "
              "it deepened):", draft, "", RETURN_SHAPE]
    return "\n".join(parts)


_LBL = r"(?:^|\n)\s*"
_NEXT = (r"(?=(?:^|\n)\s*(?:(?:STILL\s+)?OPEN|RECOMMENDATION|"
         r"RECOMMENDED DISPOSITION|RESIDUE QUESTION|SETTLED)\s*:|\Z)")
FIELD_RES = {
    "settled": re.compile(_LBL + r"SETTLED:\s*(.+?)" + _NEXT,
                          re.S | re.I),
    "open": re.compile(_LBL + r"(?:STILL\s+)?OPEN:\s*(.+?)" + _NEXT,
                       re.S | re.I),
    "recommendation": re.compile(
        _LBL + r"(?:RECOMMENDATION|RECOMMENDED DISPOSITION):\s*(.+?)"
        r"(?=(?:^|\n)\s*RESIDUE QUESTION\s*:|\Z)", re.S | re.I),
    "residue_question": re.compile(_LBL + r"RESIDUE QUESTION:\s*(.+)$",
                                   re.S | re.I),
}


def parse_reply(text):
    """Split a reply into its four fields; {} when the labeled shape
    is absent (unshaped prose keeps the gist fallback)."""
    if not text:
        return {}
    out = {}
    for name, rx in FIELD_RES.items():
        m = rx.search(text)
        if m:
            out[name] = " ".join(m.group(1).split())
    return out if len(out) >= 2 else {}


def gist_of(text, fields=None):
    """One-line gist for the decision queue: the recommendation,
    trimmed; falls back to the section scan, then the head."""
    if fields and fields.get("recommendation"):
        return excerpt(fields["recommendation"], 300)
    if not text:
        return ""
    m = re.search(r"RECOMMENDED DISPOSITION:?\s*(.+)", text, re.S | re.I)
    body = m.group(1).strip() if m else text.strip()
    return excerpt(body, 300)


def merge_payload(step_id, patch):
    """JSONB-merge a patch into a task's payload. Status is never in
    the patch - this worker cannot move a held task, by construction."""
    S.pg_exec(
        "UPDATE successbrian_os.pm_steps SET payload = payload || %s::jsonb, "
        "updated_at = now() WHERE id = %s AND status = 'held_brian'",
        (json.dumps(patch), step_id))


def load_replies(since_days=7):
    """event_id -> (ok, text) from gamma's outbox inference_result rows
    (same read verdict_applier.load_verdicts performs)."""
    rows = S.pg_rows(
        "SELECT body FROM successbrian_os.outbox "
        "WHERE message_type = 'inference_result' "
        "AND created_at > now() - (%s || ' days')::interval",
        (str(since_days),))
    out = {}
    for r in rows:
        try:
            data = json.loads(rowval(r, "body", 0))
        except Exception:
            continue
        if data.get("event_type") != "reap_infer":
            continue
        eid = data.get("event_id")
        if eid is not None:
            out[eid] = (bool(data.get("ok")),
                        (data.get("result") or {}).get("text") or "")
    return out


def flag_decision_queue(step_id, gist, prepared_at, residue=None):
    patch = {
        "einstein_prepared": True,
        "prepared_by": "Einstein (REAP 150B, gamma bus) - deepened "
                       "draft disposition, NOT a ruling",
        "prepared_at": prepared_at,
        "prepared_disposition": gist,
    }
    if residue:
        patch["residue_question"] = residue
    S.pg_exec(
        "UPDATE successbrian_os.decision_queue "
        "SET context = context || %s::jsonb, last_seen_at = now(), "
        "updated_at = now() "
        "WHERE source_ref = %s AND status = 'pending'",
        (json.dumps(patch), f"pm_steps:{step_id}"))


def disposition_record(text, chew, now, deepened, note=None):
    fields = parse_reply(text)
    rec = {
        "prepared_by": "Einstein (REAP 150B via gamma bus) - "
                       "disposition, NOT a ruling; Brian rules",
        "prepared_at": now,
        "event_id": chew.get("event_id"),
        "probe_id": chew.get("probe_id"),
        "packet_version": chew.get("packet_version",
                                   PACKET_VERSION),
        "deepened": deepened,
        "gist": gist_of(text, fields),
        "text": text,
    }
    for name in ("settled", "open", "recommendation",
                 "residue_question"):
        if fields.get(name):
            rec[name] = fields[name]
    if note:
        rec["note"] = note
    return rec, fields


def consume(tasks, dry=False):
    """Advance the two-pass state machine on any replies that landed:
    draft reply -> einstein_draft (marked draft, NOT served to Brian);
    deepen reply -> einstein_prepared (the deepened disposition)."""
    inflight = [t for t in tasks
                if (t["payload"].get("einstein_chew") or {}).get("status")
                == "dispatched"]
    if not inflight:
        return 0, 0
    replies = load_replies()
    n_drafted = n_prepared = 0
    for t in inflight:
        chew = t["payload"]["einstein_chew"]
        eid = chew.get("event_id")
        if eid not in replies:
            continue
        ok, text = replies[eid]
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        stage = chew.get("stage", "draft")
        if ok and text and stage == "draft":
            draft, _ = disposition_record(text, chew, now, deepened=False)
            draft["is_draft"] = True
            draft["note"] = ("Pass-1 draft - held for the deepen pass; "
                             "not the served disposition.")
            if not dry:
                merge_payload(t["id"], {
                    "einstein_chew": {**chew, "status": "draft_ready",
                                      "drafted_at": now},
                    "einstein_draft": draft})
            S.log(f"chew draft ready: pm_steps {t['id']} (event {eid})"
                  f" - deepen pass queued")
            n_drafted += 1
        elif ok and text and stage == "deepen":
            prepared, fields = disposition_record(text, chew, now,
                                                  deepened=True)
            if not dry:
                merge_payload(t["id"], {
                    "einstein_chew": {**chew, "status": "prepared",
                                      "prepared_at": now},
                    "einstein_prepared": prepared})
                flag_decision_queue(t["id"], prepared["gist"], now,
                                    fields.get("residue_question"))
            S.log(f"chew prepared (deepened): pm_steps {t['id']} "
                  f"(event {eid}) gist: {prepared['gist'][:90]}")
            n_prepared += 1
        elif stage == "deepen":
            # Deepen failed: the draft stands, labeled as such.
            draft = t["payload"].get("einstein_draft") or {}
            prepared = dict(draft)
            prepared["deepened"] = False
            prepared["note"] = ("Deepen pass failed; the pass-1 draft "
                                "stands as the prepared disposition.")
            prepared.pop("is_draft", None)
            if not dry:
                merge_payload(t["id"], {
                    "einstein_chew": {**chew, "status": "prepared",
                                      "prepared_at": now},
                    "einstein_prepared": prepared})
                flag_decision_queue(t["id"], prepared.get("gist", ""),
                                    now)
            S.log(f"chew deepen failed: pm_steps {t['id']} (event "
                  f"{eid}); draft stands, labeled deepened=false")
            n_prepared += 1
        else:
            if not dry:
                merge_payload(t["id"], {
                    "einstein_chew": {**chew, "status": "failed_quiet",
                                      "failed_at": now}})
            S.log(f"chew draft failed quietly: pm_steps {t['id']} "
                  f"(event {eid}); backoff {FAILED_RETRY_HOURS}h")
    return n_drafted, n_prepared


def _age(iso, now):
    try:
        return now - datetime.fromisoformat(iso)
    except Exception:
        return timedelta(days=9999)


def next_action(task, now):
    """(action, is_upgrade): action is 'deepen', 'draft', or None.
    Finishing an item (deepen) outranks starting a fresh draft;
    items prepared under an older packet version are re-chewed
    through the two-pass pattern once (upgrade)."""
    p = task["payload"]
    chew = p.get("einstein_chew") or {}
    status = chew.get("status")
    if status == "dispatched":
        if _age(chew.get("dispatched_at", ""), now) \
                <= timedelta(hours=STALE_DISPATCH_HOURS):
            return None, False
        return chew.get("stage", "draft"), bool(p.get("einstein_prepared"))
    if status == "failed_quiet":
        if _age(chew.get("failed_at", ""), now) \
                <= timedelta(hours=FAILED_RETRY_HOURS):
            return None, False
        return chew.get("stage", "draft"), bool(p.get("einstein_prepared"))
    if status == "draft_ready":
        return "deepen", False
    prepared = p.get("einstein_prepared")
    if prepared:
        if int(prepared.get("packet_version", 1)) < PACKET_VERSION:
            return "draft", True
        return None, False
    return "draft", False


def dispatch(tasks, dry=False, limit=MAX_DISPATCH_PER_RUN):
    now = datetime.now(timezone.utc)
    rank = {"deepen": 0, "draft": 1}
    planned = []
    for t in tasks:
        action, is_upgrade = next_action(t, now)
        if action:
            planned.append((rank[action], is_upgrade, t["id"], action,
                            t))
    planned.sort(key=lambda x: (x[0], x[1], x[2]))
    sent = 0
    for _, is_upgrade, _, action, t in planned:
        if sent >= limit:
            break
        prev = t["payload"].get("einstein_chew") or {}
        round_no = int(prev.get("round", 0)) + 1
        probe_id = f"discussion-chew-{t['id']}"
        if action == "deepen":
            probe_id += "-deepen"
        if round_no > 1:
            probe_id += f"-r{round_no}"
        prompt = build_deepen_prompt(t) if action == "deepen" \
            else build_prompt(t)
        packet = S.build_reap_packet(
            prompt, source=SOURCE, probe_id=probe_id,
            item_ref=f"pm_steps:{t['id']}")
        tag = f"packet v{PACKET_VERSION} {action}" \
              + (" (quality upgrade)" if is_upgrade else "")
        if dry:
            S.log(f"DRY dispatch pm_steps {t['id']} probe {probe_id} "
                  f"prompt {len(prompt)} chars, priority "
                  f"{BUS_PRIORITY}, {tag}")
            sent += 1
            continue
        event_id = S.dispatch_reap_packet(packet, source=SOURCE,
                                          priority=BUS_PRIORITY)
        merge_payload(t["id"], {
            "einstein_chew": {
                "status": "dispatched", "stage": action,
                "probe_id": probe_id, "event_id": event_id,
                "round": round_no, "priority": BUS_PRIORITY,
                "packet_version": PACKET_VERSION,
                "assembly": ASSEMBLY_STANDARD,
                "dispatched_at": now.isoformat(timespec="seconds")}})
        S.log(f"chew dispatched: pm_steps {t['id']} -> bus event "
              f"{event_id} (probe {probe_id}, priority {BUS_PRIORITY}, "
              f"{tag})")
        sent += 1
    return sent


def run(dry=False):
    try:
        tasks = [as_task(r) for r in load_tasks()]
    except Exception as e:  # DB down = not this cycle; stay quiet
        S.log(f"chew worker: task load failed ({e}); skipping cycle")
        return 0
    n_drafted, n_prepared = consume(tasks, dry=dry)
    if n_drafted or n_prepared:
        # Consume changed payloads in the DB; reload so dispatch acts
        # on fresh state (a draft that just landed gets its deepen
        # packet in the SAME cycle, not one cycle later).
        try:
            tasks = [as_task(r) for r in load_tasks()]
        except Exception:
            pass
    sent = dispatch(tasks, dry=dry)
    S.log(f"chew cycle: {len(tasks)} in scope, {n_drafted} drafted, "
          f"{n_prepared} prepared, {sent} dispatched")
    return 0


def status():
    tasks = [as_task(r) for r in load_tasks()]
    n_prepared = n_deepened = n_draft = n_flight = 0
    for t in tasks:
        p = t["payload"]
        chew = p.get("einstein_chew") or {}
        if p.get("einstein_prepared"):
            n_prepared += 1
            if p["einstein_prepared"].get("deepened"):
                n_deepened += 1
        elif chew.get("status") == "draft_ready":
            n_draft += 1
        elif chew.get("status") == "dispatched":
            n_flight += 1
    print(f"discussion-chew: {len(tasks)} held discussion tasks in "
          f"scope; {n_prepared} prepared ({n_deepened} deepened), "
          f"{n_draft} drafts awaiting deepen, {n_flight} in flight, "
          f"{len(tasks) - n_prepared - n_draft - n_flight} untouched")
    return 0


def selftest():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    task = {"id": 17213, "step_key": "ecosystem-future-planning-d06-"
            "sonic-memory-lever", "title": "Sonic memory lever",
            "payload": {
                "section": "2. Reliability", "item_text": "Stop the "
                "idle worker Sonic (~29 GB) or keep it.",
                "needs_from_brian": "Brian's call on the lever.",
                "finish_condition": "Discussed and planned.",
                "sources": ["second_brain:1", "report:~/x/report.md"],
                "einstein_draft": {"text": "SETTLED: draft text. "
                                           "RECOMMENDATION: draft "
                                           "rec."}}}
    prompt = build_prompt(task)
    check("draft packet: exact question up front",
          "QUESTION HELD FOR BRIAN: Brian's call on the lever."
          in prompt)
    check("draft packet: constraints + return shape",
          "STANDING CONSTRAINTS" in prompt
          and "Sonic-only, no fallbacks" in prompt
          and "RESIDUE QUESTION:" in prompt)
    deep = build_deepen_prompt(task)
    check("deepen packet: carries the draft + the attack",
          "YOUR DRAFT DISPOSITION (attack it" in deep
          and "SETTLED: draft text." in deep
          and "Attack the draft" in deep)
    check("deepen packet: record + constraints ride along",
          "RECORD MATERIAL" in deep and "STANDING CONSTRAINTS" in deep)
    pkt = S.build_reap_packet(prompt, source="selftest",
                              probe_id="discussion-chew-selftest",
                              item_ref="pm_steps:0")
    check("packet respects the 500-token ceiling",
          pkt["max_tokens"] == S.REAP_MAX_TOKENS == 500)
    sample = ("SETTLED: The record shows X [SB 109780].\n"
              "OPEN: Y remains undecided.\n"
              "RECOMMENDATION: Rule to keep it, then plan the build "
              "in the January pass.\n"
              "RESIDUE QUESTION: Brian - keep or cut? Context: it "
              "frees ~29 GB.")
    fields = parse_reply(sample)
    check("reply parses into distinct fields",
          fields.get("settled", "").startswith("The record shows X")
          and fields.get("recommendation", "").startswith("Rule to")
          and fields.get("residue_question", "").startswith("Brian"))
    check("gist is the recommendation",
          gist_of(sample, fields).startswith("Rule to keep it"))
    now = datetime.now(timezone.utc)
    check("draft_ready -> deepen next",
          next_action({"payload": {"einstein_chew":
                                   {"status": "draft_ready"}}}, now)
          == ("deepen", False))
    check("fresh dispatch is not re-chewed",
          next_action({"payload": {"einstein_chew": {
              "status": "dispatched",
              "dispatched_at": now.isoformat()}}}, now) == (None, False))
    check("v1-prepared re-chews as upgrade draft",
          next_action({"payload": {"einstein_prepared":
                                   {"packet_version": 1}}}, now)
          == ("draft", True))
    check("v3-deepened prepared is final",
          next_action({"payload": {"einstein_prepared":
                                   {"packet_version": 3,
                                    "deepened": True}}}, now)
          == (None, False))
    check("excerpt trims whole-sentence",
          excerpt("One. Two. " + "x" * 500, 20) in ("One. Two.", "One."))
    failed = [n for n, ok in checks if not ok]
    print(f"selftest: {len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    if mode == "run":
        sys.exit(run())
    elif mode == "dry-run":
        sys.exit(run(dry=True))
    elif mode == "status":
        sys.exit(status())
    elif mode == "selftest":
        sys.exit(selftest())
    else:
        print("usage: discussion_chew_worker.py run | dry-run | "
              "status | selftest")
        sys.exit(2)
