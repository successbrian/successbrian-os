#!/usr/bin/env python3
"""Discussion Chew Worker - Einstein (REAP 150B) chews held
discussion tasks so each item reaches Brian pre-chewed: worked
against the record, with a prepared disposition.

Commissioned by Brian 2026-12-05 12:48 CST ("it's nice if reap 150b
can chew through when it can"); packet standard replaced 2026-12-05
per the reap-packet deep dig (research_notes/
reap-packet-deep-dig-20261205/report.md): the OUTSTANDING-PACKET
pipeline. Assembly is a multi-step build of written queue jobs,
orchestrated here under creator 'packet-assembly' (never 'sonic' -
the coded CREATOR_SCOPE rule limits a sonic creator to
Morpheus/Penny jobs, and this pipeline needs Sonic-tier jobs):

  Step 0 SELECT (deterministic, here): held discussion tasks whose
    package is missing or below the current packet version.
  Step 1 FETCH (morpheus_queue 'packet-fetch' jobs, one per source
    class, tools/pm/packet_assembly.py via engine_runner handlers):
    second-brain cluster, rulings (ruling_census +
    altair.brian_decisions + SB decisions), PM history, Atlas walk,
    calendar/capacity, desk/people named lookups, live probes.
    Fragments carry provenance; empty searches return ABSENCE
    records, never inferred negatives.
  Step 2 RECONCILE (morpheus_queue 'packet-reconcile'): dedupe,
    conflict-pairing (both sides cited), LIVE-VERIFY of numeric
    claims (record facts go stale).
  Step 3 SYNTHESIZE (one sonic_queue 'chat' job): selects decisive
    fragments per package section, writes knows/unknowns/
    constraints, drafts the thinking assignment, lays the section
    plan (rich topics get more sections, never fatter cut-up facts).
  Step 4 PACKETIZE (deterministic, here): the 7-section package -
    1 THE QUESTION, 2 WHAT WE KNOW, 3 WHAT WE DON'T KNOW,
    4 CONSTRAINTS THAT BIND, 5 RELATED FACTS, 6 CONFLICTS ON
    RECORD, 7 THE THINKING ASSIGNMENT - split into feeder-chain
    packets (chain_index/chain_total, probes discussion-chew-<id>-
    s<n> and -final), dispatched on the gamma bus at priority 2
    (filler lane; chewing never competes with chat/intake/clerk).
  Step 5 EINSTEIN: section passes -> final integration pass ->
    DEEPEN pass (Einstein attacks its own draft, rewrites deepened;
    the draft stays on record marked as draft).
  Step 6 COLLECT -> Sonic citation spot-check ('chat' job) ->
    write back: einstein_prepared on the pm_steps payload (full
    text + parsed fields + gist), einstein_package beside it, and
    the decision_queue row flagged prepared with the gist.

HARD RULES (Brian's commission):
  - Einstein PREPARES, never rules. This worker never changes a
    task's status; held_brian closes only by Brian's ruling
    write-back. merge_payload even guards on status='held_brian'.
  - Opportunistic: bus/Einstein busy or down -> wait quietly (no
    retry storms, no failure spam; log and move on). Per-item
    completion window is 24h; gamma's 900s per-pass runway is a
    per-pass limit, not a deadline - time is bought with sections.
  - Einstein passes ride the shared REAP_MAX_TOKENS ceiling,
    raised to 4000 by Brian's ruling (2026-12-06: generous budgets
    for the judgment seat; the 500 cap was agent-side, proven for
    reliability only, and the 2026-12-05 chew run showed it
    returning stubs - that finding is on record, not patched over
    silently).

Run by the discussion-chew.timer user timer every 30 minutes.
State lives on each task's payload under 'assembly' (plus the
einstein_draft / einstein_prepared / einstein_package records).
Interim (v1-v3) dispositions are archived under
'superseded_dispositions' when a task is re-chewed to this
standard - kept on record, marked superseded, never deleted.

Usage:
  discussion_chew_worker.py run [--dry] [--only STEP_ID]
  discussion_chew_worker.py status
  discussion_chew_worker.py selftest
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common as S  # noqa: E402
import packet_assembly as PA  # noqa: E402

PROJECT_KEY = "ecosystem-future-planning"
SOURCE = "discussion-chew-worker"
CREATOR = PA.CREATOR               # 'packet-assembly' (dig spec)
BUS_PRIORITY = 2                   # filler lane (Brian 2026-11-15)
QUEUE_PRIORITY = 10                # below default engine-queue work
PACKET_VERSION = 4                 # v4 = outstanding-packet pipeline
ASSEMBLY_STANDARD = PA.STANDARD
MAX_NEW_ASSEMBLIES_PER_RUN = 2
MAX_EINSTEIN_PER_RUN = 3
STALE_LEG_HOURS = 24               # Einstein leg unanswered -> re-send
STAGE_RETRY_HOURS = 6              # failed queue stage -> quiet backoff
MAX_STAGE_RETRIES = 2
MAX_LEG_RESENDS = 2

PREAMBLE = (
    "You are Einstein (REAP 150B), the judgment seat of SuccessBrian "
    "OS. You PREPARE; Brian Lathe rules. Nothing you return decides "
    "or authorizes anything - a recommendation that needs Brian's "
    "ruling comes back as the residue question, never as a decision. "
    "Outward actions (sending, contacting, buying, publishing) are "
    "never recommended as decided. Unknown means NOT ON RECORD - "
    "never convert an absence into a negative fact."
)

RETURN_SHAPE = (
    "RETURN SHAPE - reply with exactly these four labeled fields, "
    "the whole reply inside the token budget:\n"
    "SETTLED: what the record already establishes, with citations "
    "(use the [source - ref - date] citations from the package)\n"
    "OPEN: what genuinely remains undecided\n"
    "RECOMMENDATION: the draft disposition you recommend, and the "
    "planning step that follows it\n"
    "RESIDUE QUESTION: ONE narrowed question for Brian, context "
    "attached - or NONE if the record settles the item"
)

SECTION_SHAPE = (
    "Return findings for THIS SECTION ONLY, two labeled fields:\n"
    "SETTLED: what this section's material establishes, with "
    "citations\n"
    "OPEN: what this section leaves undecided\n"
    "No final disposition - the integration pass writes it."
)


# ------------------------------------------------------------ utilities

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


def merge_payload(step_id, patch):
    """JSONB-merge a patch into a task's payload. Status is never in
    the patch - this worker cannot move a held task, by construction."""
    S.pg_exec(
        "UPDATE successbrian_os.pm_steps SET payload = payload || %s::jsonb, "
        "updated_at = now() WHERE id = %s AND status = 'held_brian'",
        (json.dumps(patch), step_id))


def replace_payload(step_id, payload):
    """Full payload replace (used only by the supersede archive,
    which must REMOVE the interim keys, something a merge cannot
    do). Status untouched."""
    S.pg_exec(
        "UPDATE successbrian_os.pm_steps SET payload = %s::jsonb, "
        "updated_at = now() WHERE id = %s AND status = 'held_brian'",
        (json.dumps(payload), step_id))


def load_replies(since_days=7):
    """event_id -> (ok, text) from gamma's outbox inference_result
    rows (the proven reply path; same read verdict_applier uses)."""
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


QUEUE_TABLES = {"morpheus": "successbrian_os.morpheus_queue",
                "sonic": "successbrian_os.sonic_queue"}


def queue_job(engine, job_id):
    """(status, result) for one engine-queue job; result parsed from
    its JSON text when possible."""
    if not job_id:
        return None, None
    row = S.pg_one(
        f"SELECT status, result FROM {QUEUE_TABLES[engine]} "
        "WHERE id = %s", (job_id,))
    if not row:
        return None, None
    status, result = rowval(row, "status", 0), rowval(row, "result", 1)
    if isinstance(result, str) and result.strip():
        try:
            return status, json.loads(result)
        except Exception:
            return status, {"text": result}
    return status, result


# ------------------------------------------------------------ reply parse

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
    if fields and fields.get("recommendation"):
        return excerpt(fields["recommendation"], 300)
    if not text:
        return ""
    m = re.search(r"RECOMMENDED DISPOSITION:?\s*(.+)", text, re.S | re.I)
    body = m.group(1).strip() if m else text.strip()
    return excerpt(body, 300)


def disposition_record(text, asm, now, deepened, note=None):
    fields = parse_reply(text)
    rec = {
        "prepared_by": "Einstein (REAP 150B via gamma bus) - "
                       "disposition, NOT a ruling; Brian rules",
        "prepared_at": now,
        "packet_version": PACKET_VERSION,
        "assembly": ASSEMBLY_STANDARD,
        "deepened": deepened,
        "gist": gist_of(text, fields),
        "text": text,
    }
    if asm:
        rec["run_id"] = asm.get("run_id")
        rec["sections"] = len(asm.get("section_events") or {})
    for name in ("settled", "open", "recommendation",
                 "residue_question"):
        if fields.get(name):
            rec[name] = fields[name]
    if note:
        rec["note"] = note
    return rec, fields


def flag_decision_queue(step_id, gist, prepared_at, residue=None,
                        spot=None):
    patch = {
        "einstein_prepared": True,
        "prepared_by": "Einstein (REAP 150B, gamma bus) - deepened "
                       "draft disposition, NOT a ruling",
        "prepared_at": prepared_at,
        "prepared_disposition": gist,
        "assembly": ASSEMBLY_STANDARD,
    }
    if residue:
        patch["residue_question"] = residue
    if spot:
        patch["citation_spot_check"] = spot
    S.pg_exec(
        "UPDATE successbrian_os.decision_queue "
        "SET context = context || %s::jsonb, last_seen_at = now(), "
        "updated_at = now() "
        "WHERE source_ref = %s AND status = 'pending'",
        (json.dumps(patch), f"pm_steps:{step_id}"))


# ------------------------------------------------------------ supersede

def supersede_payload(payload):
    """Archive interim (pre-v4) disposition records under
    'superseded_dispositions' and drop the live interim keys. Pure
    dict transform; the caller writes it back."""
    out = dict(payload)
    archived = list(out.get("superseded_dispositions") or [])
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for key, kind in (("einstein_prepared", "prepared"),
                      ("einstein_draft", "draft")):
        rec = out.pop(key, None)
        if rec:
            archived.append({
                "kind": kind,
                "packet_version": rec.get("packet_version"),
                "assembly": rec.get("assembly",
                                    "interim-2026-12-05-quality-bar"),
                "prepared_at": rec.get("prepared_at"),
                "event_id": rec.get("event_id"),
                "deepened": rec.get("deepened"),
                "gist": rec.get("gist"),
                "text": rec.get("text"),
                "superseded_at": now,
                "superseded_by": ASSEMBLY_STANDARD})
    out.pop("einstein_chew", None)
    if archived:
        out["superseded_dispositions"] = archived
    return out


def needs_assembly(task):
    """Step 0 (select): a task needs the pipeline when it has no
    current-version prepared disposition and no live assembly."""
    p = task["payload"]
    prep = p.get("einstein_prepared")
    if prep and int(prep.get("packet_version", 1)) >= PACKET_VERSION:
        return False
    asm = p.get("assembly")
    if asm and asm.get("stage") not in (None, "held"):
        return False
    return True


def start_assembly(task, dry=False):
    p = task["payload"]
    if p.get("einstein_prepared") or p.get("einstein_draft") \
            or p.get("einstein_chew"):
        p = supersede_payload(p)
        if not dry:
            replace_payload(task["id"], p)
            task["payload"] = p
    spec = PA.plan_for(task)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    asm = {"run_id": f"asm-{task['id']}-"
                     f"{datetime.now(timezone.utc):%H%M%S}",
           "stage": "fetching", "spec": spec, "started_at": now,
           "standard": ASSEMBLY_STANDARD, "fetch_jobs": {},
           "retries": {}}
    jobs = {}
    if not dry:
        slim_task = {"id": task["id"], "step_key": task["step_key"],
                     "title": task["title"],
                     "payload": {"project_key": PROJECT_KEY,
                                 "sources": p.get("sources") or []}}
        for fclass in spec["classes"]:
            jid = S.morpheus_enqueue(
                CREATOR, "packet-fetch",
                f"chew fetch {fclass}: pm_steps {task['id']}",
                {"task": slim_task, "spec": spec, "fclass": fclass,
                 "run_id": asm["run_id"]},
                source_ref=f"pm_steps:{task['id']}",
                priority=QUEUE_PRIORITY)
            jobs[fclass] = jid
        asm["fetch_jobs"] = jobs
        merge_payload(task["id"], {"assembly": asm})
    S.log(f"chew assembly started: pm_steps {task['id']} "
          f"({len(spec['classes'])} fetch classes, creator {CREATOR})")
    return asm


# ------------------------------------------------------------ rendering

def question_block(task):
    p = task["payload"]
    lines = [f"ITEM: {task['title']} (pm_steps:{task['id']}, project "
             f"{PROJECT_KEY}, discussion task held for Brian)"]
    if p.get("needs_from_brian"):
        lines.append(f"QUESTION HELD FOR BRIAN: "
                     f"{p['needs_from_brian']}")
    if p.get("item_text"):
        lines.append(f"DETAIL: {p['item_text']}")
    if p.get("finish_condition"):
        lines.append("FINISH CONDITION (the task completes when): "
                     f"{p['finish_condition']}")
    lines.append("WHAT IT GATES: the ecosystem-future-planning "
                 "project cannot complete until this item is "
                 "discussed AND planned (Brian's rule, 2026-12-05).")
    return "\n".join(lines)


def frag_line(f):
    line = f"- {f['text']} {PA.cite(f)} (authority: {f['authority']})"
    for extra in f.get("also") or []:
        line += f" also {extra}"
    return line


def absence_line(a):
    return (f"- NOT ON RECORD: searched {a['store']} for "
            f"{a['terms']} - {a['note']}")


def pick(frags, idxs):
    out = []
    for i in idxs or []:
        if isinstance(i, int) and 0 <= i < len(frags):
            out.append(frags[i])
    return out


def render_package(task, asm):
    """The 7-section package (dig template section 4) from the
    reconciled fragments + Sonic's synthesis selections. Fragments
    travel whole, cited; constraints are gathered rulings, verbatim;
    absences are named searches, never inferred negatives."""
    frags = asm["fragments"]
    syn = asm["synthesis"]
    L = [f"PACKAGE - {task['title']}",
         f"Assembled {asm.get('packetized_at', '')} by "
         f"{CREATOR} under {ASSEMBLY_STANDARD}.", "",
         "1. THE QUESTION", question_block(task), "",
         "2. WHAT WE KNOW"]
    L += [frag_line(f) for f in pick(frags, syn.get("knows"))] \
        or ["- (no fragment survived selection)"]
    L += ["", "3. WHAT WE DON'T KNOW"]
    L += [f"- {u}" for u in syn.get("unknowns") or []]
    L += [absence_line(a) for a in asm.get("absences") or []]
    if asm.get("verified"):
        L += [f"- VERIFIED LIVE: {v}" for v in asm["verified"]]
    L += ["", "4. CONSTRAINTS THAT BIND", PREAMBLE]
    L += [frag_line(f) for f in pick(frags, syn.get("constraints"))] \
        or ["- (no gathered ruling fragment bears directly; the "
            "preamble above still binds)"]
    L += ["", "5. RELATED FACTS"]
    L += [frag_line(f) for f in pick(frags, syn.get("related"))] \
        or ["- (none selected)"]
    L += ["", "6. CONFLICTS ON RECORD"]
    confs = asm.get("conflicts") or []
    if confs:
        for c in confs:
            L.append(f"- SIDE A: {c['a_text']} {c['a_cite']}")
            L.append(f"  SIDE B: {c['b_text']} {c['b_cite']}")
            L.append(f"  NOTE: {c['note']} Do not silently resolve "
                     "this; carry it to the recommendation or the "
                     "residue question.")
    else:
        L.append("- (no conflict pairs found by reconcile)")
    L += ["", "7. THE THINKING ASSIGNMENT",
          syn.get("thinking_assignment") or
          "Work the question against sections 2-6 and return the "
          "four-field disposition."]
    return "\n".join(L)


def section_packet(task, asm, idx, section):
    frags = asm["fragments"]
    total = len(asm["synthesis"]["sections"]) + 1
    L = [PREAMBLE, "",
         f"PACKET {idx + 1} of {total} - section "
         f"'{section['name']}' of the package for pm_steps:"
         f"{task['id']}.", "",
         "1. THE QUESTION", question_block(task), "",
         f"SECTION MATERIAL - {section['name']}"]
    L += [frag_line(f) for f in pick(frags, section.get("frags"))] \
        or ["- (no fragments assigned to this section)"]
    for c in asm.get("conflicts") or []:
        L.append(f"CONFLICT ON RECORD: A: {c['a_text']} {c['a_cite']} "
                 f"| B: {c['b_text']} {c['b_cite']}")
    L += ["", SECTION_SHAPE]
    return "\n".join(L)


def _extracts(asm):
    """The load-bearing package extracts (knows / constraints /
    conflicts) rendered compactly. The full package is NOT re-sent
    to Einstein's later passes: on pm_steps 17209 the 25,466-char
    package + draft left the deepen pass no room - it returned 500
    tokens of preamble and no disposition (measured 2026-12-05).
    Sections carry the whole picture in the section passes; the
    integration and deepen passes work from extracts + returns."""
    frags = asm["fragments"]
    syn = asm["synthesis"]
    L = ["WHAT WE KNOW (extract):"]
    L += [frag_line(f) for f in pick(frags, syn.get("knows"))]
    L += ["", "CONSTRAINTS THAT BIND (extract):", PREAMBLE]
    L += [frag_line(f) for f in pick(frags, syn.get("constraints"))]
    confs = asm.get("conflicts") or []
    if confs:
        L += ["", "CONFLICTS ON RECORD:"]
        for c in confs:
            L.append(f"- A: {c['a_text']} {c['a_cite']} | B: "
                     f"{c['b_text']} {c['b_cite']}")
    return L


def integration_packet(task, asm):
    L = [PREAMBLE, "",
         "FINAL INTEGRATION PASS - the section passes have "
         "reported; write the disposition for the whole item.", "",
         "1. THE QUESTION", question_block(task), "",
         "7. THE THINKING ASSIGNMENT",
         asm["synthesis"].get("thinking_assignment") or
         "Work the question against the section returns.", ""]
    L += _extracts(asm)
    L += ["", "SECTION RETURNS:"]
    for i, name in enumerate(asm.get("section_names") or []):
        L.append(f"--- section '{name}' ---")
        L.append((asm.get("section_replies") or {}).get(str(i))
                 or "(no return)")
    L += ["", RETURN_SHAPE]
    return "\n".join(L)


def deepen_packet(task, asm, draft_text):
    L = [PREAMBLE, "",
         "DEEPEN PASS - your draft disposition is FIRST below. "
         "Attack it: what is shallow, what is asserted without "
         "record support, what is missing, where the recommendation "
         "is weak. Then rewrite it DEEPENED in the same four-field "
         "shape. Skip preamble - begin at SETTLED.", ""]
    if asm.get("redo_note"):
        L += [f"NOTE: {asm['redo_note']}", ""]
    L += ["YOUR DRAFT DISPOSITION:", draft_text, "",
          "THE THINKING ASSIGNMENT:",
          asm["synthesis"].get("thinking_assignment") or "", ""]
    L += _extracts(asm)
    L += ["", RETURN_SHAPE]
    return "\n".join(L)


def synthesis_prompt(task, asm):
    frags = asm["fragments"]
    L = ["You are the synthesis step of a packet-assembly pipeline. "
         "You SELECT and organize; you do not invent facts. The "
         "fragments below are the whole record for this item - each "
         "carries provenance and an authority label.", "",
         "THE QUESTION", question_block(task), "",
         "FRAGMENTS (index - class - citation - authority):"]
    for i, f in enumerate(frags):
        L.append(f"[{i}] ({f['fclass']}) {PA.cite(f)} "
                 f"({f['authority']}): {f['text']}")
    L += ["", "ABSENCE RECORDS (searches that found nothing - these "
          "feed WHAT WE DON'T KNOW verbatim):"]
    L += [absence_line(a) for a in asm.get("absences") or []] \
        or ["- (none)"]
    L += ["", "CONFLICT PAIRS (both sides stay in the package):"]
    for c in asm.get("conflicts") or []:
        L.append(f"- A: {c['a_text']} {c['a_cite']} | B: {c['b_text']} "
                 f"{c['b_cite']}")
    L += ["", "Reply with ONLY a JSON object, no prose around it:",
          '{"knows": [fragment indexes for WHAT WE KNOW - the '
          'decisive ones],',
          ' "constraints": [indexes of ruling fragments that bind '
          'this topic],',
          ' "related": [indexes for RELATED FACTS],',
          ' "unknowns": ["genuine unknowns, phrased as open records '
          'or named holes - never invented negatives"],',
          ' "thinking_assignment": "the precise thinking assignment '
          'for Einstein: what to weigh, what would change the '
          'answer, what the recommendation must contain",',
          ' "sections": [{"name": "...", "frags": [indexes]}] - '
          'the section plan: split the package into feeder '
          'sections (2-5), each small enough for one focused pass; '
          'rich topics get more sections, never fatter fragments. '
          'Every knows/constraints fragment index must appear in '
          'some section.}']
    return "\n".join(L)


def spotcheck_prompt(task, asm, disposition_text):
    L = ["Citation spot-check. Below is a prepared disposition and "
         "the record fragments from its package. For every factual "
         "claim in the disposition that carries a citation, check "
         "the cited fragment actually supports it. Reply with "
         "exactly one line: 'VERDICT: PASS' if every cited claim "
         "is supported, or 'VERDICT: FAIL - ' followed by one short "
         "line per unsupported or miscited claim.", "",
         "DISPOSITION:", disposition_text, "", "FRAGMENTS:"]
    L += [frag_line(f) for f in asm["fragments"]]
    return "\n".join(L)


def parse_synthesis(text):
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        syn = json.loads(m.group(0))
    except Exception:
        return None
    if not isinstance(syn, dict) or "sections" not in syn:
        return None
    syn.setdefault("knows", [])
    syn.setdefault("constraints", [])
    syn.setdefault("related", [])
    syn.setdefault("unknowns", [])
    return syn


# ------------------------------------------------------------ state machine

def _now():
    return datetime.now(timezone.utc)


def _age(iso, now):
    try:
        return now - datetime.fromisoformat(iso)
    except Exception:
        return timedelta(days=9999)


def _fail_stage(task, asm, stage, why, dry):
    retries = asm.setdefault("retries", {})
    retries[stage] = int(retries.get(stage, 0)) + 1
    asm["failed_stage"] = stage
    asm["failed_at"] = _now().isoformat(timespec="seconds")
    asm["stage"] = "held" if retries[stage] > MAX_STAGE_RETRIES \
        else "retry_wait"
    S.log(f"chew stage failed quietly: pm_steps {task['id']} stage "
          f"{stage} ({why}); retry {retries[stage]}/"
          f"{MAX_STAGE_RETRIES}")
    if not dry:
        merge_payload(task["id"], {"assembly": asm})
    return "failed"


def _dispatch_einstein(task, prompt, probe_id, section, chain_index,
                         chain_total, dry):
    packet = S.build_reap_packet(
        prompt, source=SOURCE, probe_id=probe_id, section=section,
        chain_index=chain_index, chain_total=chain_total,
        item_ref=f"pm_steps:{task['id']}")
    if dry:
        S.log(f"DRY einstein dispatch pm_steps {task['id']} probe "
              f"{probe_id} ({len(prompt)} chars, priority "
              f"{BUS_PRIORITY})")
        return -1
    return S.dispatch_reap_packet(packet, source=SOURCE,
                                  priority=BUS_PRIORITY)


def advance(task, replies, budget, dry=False):
    """Advance one task's assembly by one transition. Returns a
    short action string for the cycle log. Never touches status."""
    p = task["payload"]
    asm = p.get("assembly")
    now = _now()
    if not asm:
        if needs_assembly(task) and budget["new"] > 0:
            budget["new"] -= 1
            start_assembly(task, dry=dry)
            return "started"
        return None
    stage = asm.get("stage")
    tid = task["id"]

    if stage == "retry_wait":
        if _age(asm.get("failed_at", ""), now) \
                <= timedelta(hours=STAGE_RETRY_HOURS):
            return None
        # Redo from the stage BEFORE the failed one: its transition
        # re-creates the failed step's job/leg deterministically.
        restart = {"fetching": "fetching",
                   "reconciling": "fetching",
                   "synthesizing": "reconciling",
                   "integrating": "sections",
                   "deepening": "integrating",
                   "spotchecking": "deepening"}.get(
                       asm.get("failed_stage"), "fetching")
        if restart == "fetching" \
                and asm.get("failed_stage") == "fetching":
            asm["fetch_jobs"] = {}
        asm["stage"] = stage = restart

    if stage == "fetching":
        jobs = asm.get("fetch_jobs") or {}
        if not jobs:  # retry path: re-enqueue the fetch set
            spec = asm["spec"]
            slim_task = {"id": tid, "step_key": task["step_key"],
                         "title": task["title"],
                         "payload": {"project_key": PROJECT_KEY,
                                     "sources":
                                     p.get("sources") or []}}
            for fclass in spec["classes"]:
                jobs[fclass] = S.morpheus_enqueue(
                    CREATOR, "packet-fetch",
                    f"chew fetch {fclass}: pm_steps {tid}",
                    {"task": slim_task, "spec": spec,
                     "fclass": fclass, "run_id": asm["run_id"]},
                    source_ref=f"pm_steps:{tid}",
                    priority=QUEUE_PRIORITY)
            asm["fetch_jobs"] = jobs
            if not dry:
                merge_payload(tid, {"assembly": asm})
            return "refetching"
        states = {fc: queue_job("morpheus", jid)
                  for fc, jid in jobs.items()}
        if any(s == "failed" for s, _ in states.values()):
            return _fail_stage(task, asm, "fetching",
                               "a fetch job failed", dry)
        if not all(s == "done" for s, _ in states.values()):
            return None
        n_frags, absences = 0, []
        for fc, (_, res) in states.items():
            if isinstance(res, dict):
                n_frags += int(res.get("fragments") or 0)
                absences += res.get("absences") or []
        asm["absences"] = absences
        if not dry:
            asm["reconcile_job"] = S.morpheus_enqueue(
                CREATOR, "packet-reconcile",
                f"chew reconcile: pm_steps {tid}",
                {"run_id": asm["run_id"], "step_id": tid,
                 "fetch_kinds": list(jobs.keys())},
                source_ref=f"pm_steps:{tid}", priority=QUEUE_PRIORITY)
            asm["stage"] = "reconciling"
            merge_payload(tid, {"assembly": asm})
        S.log(f"chew fetched: pm_steps {tid} - {n_frags} fragments "
              f"staged, {len(absences)} absences; reconcile queued")
        return "fetched"

    if stage == "reconciling":
        status, res = queue_job("morpheus", asm.get("reconcile_job"))
        if status == "failed":
            return _fail_stage(task, asm, "reconciling",
                               "reconcile job failed", dry)
        if status != "done":
            return None
        staged = PA.read_staging(asm["run_id"], "reconciled")
        if not staged:
            return _fail_stage(task, asm, "reconciling",
                               "reconciled staging row missing", dry)
        asm["fragments"] = staged.get("fragments") or []
        asm["conflicts"] = staged.get("conflicts") or []
        asm["verified"] = staged.get("verified") or []
        if staged.get("absences"):
            asm["absences"] = staged["absences"]
        if not dry:
            asm["synthesis_job"] = S.sonic_enqueue(
                CREATOR, "chat",
                f"chew synthesis: pm_steps {tid}",
                {"prompt": synthesis_prompt(task, asm),
                 "max_tokens": 4000, "temperature": 0.2},
                source_ref=f"pm_steps:{tid}", priority=QUEUE_PRIORITY)
            asm["stage"] = "synthesizing"
            merge_payload(tid, {"assembly": asm})
        S.log(f"chew reconciled: pm_steps {tid} - "
              f"{len(asm['fragments'])} fragments, "
              f"{len(asm['conflicts'])} conflicts; synthesis queued")
        return "reconciled"

    if stage == "synthesizing":
        status, res = queue_job("sonic", asm.get("synthesis_job"))
        if status == "failed":
            return _fail_stage(task, asm, "synthesizing",
                               "synthesis job failed", dry)
        if status != "done":
            return None
        syn = parse_synthesis((res or {}).get("text", ""))
        if syn is None:
            return _fail_stage(task, asm, "synthesizing",
                               "synthesis reply was not usable JSON",
                               dry)
        asm["synthesis"] = syn
        asm["packetized_at"] = now.isoformat(timespec="seconds")
        asm["package"] = render_package(task, asm)
        sections = syn.get("sections") or []
        asm["section_names"] = [s.get("name", f"section {i + 1}")
                                for i, s in enumerate(sections)]
        if not dry:
            merge_payload(tid, {
                "assembly": asm,
                "einstein_package": {
                    "text": asm["package"],
                    "assembled_at": asm["packetized_at"],
                    "standard": ASSEMBLY_STANDARD,
                    "fragments": len(asm["fragments"]),
                    "conflicts": len(asm["conflicts"]),
                    "sections": len(sections)}})
        S.log(f"chew packetized: pm_steps {tid} - package "
              f"{len(asm['package'])} chars, {len(sections)} sections")
        # fall through: dispatch section packets this same cycle
        stage = asm["stage"] = "sections"
        asm["section_events"] = {}

    if stage == "sections":
        events = asm.setdefault("section_events", {})
        sections = asm["synthesis"]["sections"]
        # dispatch any section not yet sent (Einstein budget-capped)
        for i, section in enumerate(sections):
            if str(i) in events:
                continue
            if budget["einstein"] <= 0:
                if not dry and events:
                    merge_payload(tid, {"assembly": asm})
                return "sections-partial"
            budget["einstein"] -= 1
            probe = f"discussion-chew-{tid}-s{i + 1}"
            eid = _dispatch_einstein(
                task, section_packet(task, asm, i, section), probe,
                section.get("name"), i + 1, len(sections) + 1, dry)
            events[str(i)] = {"event_id": eid, "probe_id": probe,
                              "sent_at": now.isoformat(
                                  timespec="seconds"),
                              "resends": 0}
            if not dry:
                merge_payload(tid, {"assembly": asm})
            S.log(f"chew section dispatched: pm_steps {tid} s{i + 1}"
                  f" -> bus event {eid}")
            return "section-sent"
        # all sent: collect replies
        got = {}
        waiting = False
        for i in range(len(sections)):
            ev = events[str(i)]
            eid = ev["event_id"]
            if eid in replies:
                ok, text = replies[eid]
                got[str(i)] = text if ok and text else \
                    "(section pass returned no usable text)"
            elif _age(ev.get("sent_at", ""), now) \
                    > timedelta(hours=STALE_LEG_HOURS) \
                    and ev.get("resends", 0) < MAX_LEG_RESENDS \
                    and budget["einstein"] > 0:
                budget["einstein"] -= 1
                ev["resends"] = ev.get("resends", 0) + 1
                ev["event_id"] = _dispatch_einstein(
                    task, section_packet(task, asm, i,
                                         sections[i]),
                    ev["probe_id"], sections[i].get("name"),
                    i + 1, len(sections) + 1, dry)
                ev["sent_at"] = now.isoformat(timespec="seconds")
                waiting = True
                if not dry:
                    merge_payload(tid, {"assembly": asm})
                S.log(f"chew section re-sent: pm_steps {tid} s{i + 1}")
            else:
                waiting = True
        if waiting:
            return None
        asm["section_replies"] = got
        if budget["einstein"] <= 0:
            if not dry:
                merge_payload(tid, {"assembly": asm})
            return "sections-collected"
        budget["einstein"] -= 1
        probe = f"discussion-chew-{tid}-final"
        eid = _dispatch_einstein(
            task, integration_packet(task, asm), probe, "final",
            len(sections) + 1, len(sections) + 1, dry)
        asm["integration"] = {"event_id": eid, "probe_id": probe,
                              "sent_at": now.isoformat(
                                  timespec="seconds"), "resends": 0}
        asm["stage"] = "integrating"
        if not dry:
            merge_payload(tid, {"assembly": asm})
        S.log(f"chew integration dispatched: pm_steps {tid} -> bus "
              f"event {eid}")
        return "integration-sent"

    if stage == "integrating":
        leg = asm.get("integration") or {}
        eid = leg.get("event_id")
        if eid in replies:
            ok, text = replies[eid]
            now_iso = now.isoformat(timespec="seconds")
            if ok and text:
                draft, dfields = disposition_record(
                    text, asm, now_iso, deepened=False)
                if len(dfields) < 2:
                    # A title-only or preamble-only reply is not a
                    # draft (pm_steps 17209's first integration pass
                    # returned a 66-char title line). Fail the leg;
                    # the retry re-dispatches integration with the
                    # compact packet.
                    return _fail_stage(
                        task, asm, "integrating",
                        "integration reply carried no parseable "
                        "disposition fields", dry)
                draft["is_draft"] = True
                draft["note"] = ("Integration-pass draft - held for "
                                 "the deepen pass; not the served "
                                 "disposition.")
                if budget["einstein"] <= 0:
                    if not dry:
                        merge_payload(tid, {"assembly": asm,
                                            "einstein_draft": draft})
                    return "drafted"
                budget["einstein"] -= 1
                probe = f"discussion-chew-{tid}-deepen"
                deid = _dispatch_einstein(
                    task, deepen_packet(task, asm, text), probe,
                    "deepen", 0, None, dry)
                asm["deepen"] = {"event_id": deid, "probe_id": probe,
                                 "sent_at": now_iso, "resends": 0}
                asm["stage"] = "deepening"
                if not dry:
                    merge_payload(tid, {"assembly": asm,
                                        "einstein_draft": draft})
                S.log(f"chew draft in: pm_steps {tid}; deepen "
                      f"dispatched -> bus event {deid}")
                return "deepen-sent"
            return _fail_stage(task, asm, "integrating",
                               "integration reply empty/failed", dry)
        if _age(leg.get("sent_at", ""), now) \
                > timedelta(hours=STALE_LEG_HOURS) \
                and leg.get("resends", 0) < MAX_LEG_RESENDS \
                and budget["einstein"] > 0:
            budget["einstein"] -= 1
            leg["resends"] = leg.get("resends", 0) + 1
            leg["event_id"] = _dispatch_einstein(
                task, integration_packet(task, asm),
                leg["probe_id"], "final",
                len(asm["synthesis"]["sections"]) + 1,
                len(asm["synthesis"]["sections"]) + 1, dry)
            leg["sent_at"] = now.isoformat(timespec="seconds")
            if not dry:
                merge_payload(tid, {"assembly": asm})
            return "integration-resent"
        return None

    if stage == "deepening":
        leg = asm.get("deepen") or {}
        eid = leg.get("event_id")
        now_iso = now.isoformat(timespec="seconds")
        if eid in replies:
            ok, text = replies[eid]
            draft = p.get("einstein_draft") or {}
            if ok and text:
                prepared, fields = disposition_record(
                    text, asm, now_iso, deepened=True)
                if len(fields) < 2 and len(parse_reply(
                        draft.get("text", ""))) < 2:
                    # Deepen returned no usable fields AND the draft
                    # itself is thin - nothing worth serving. Fail
                    # the leg; the retry redoes integration first.
                    return _fail_stage(
                        task, asm, "deepening",
                        "deepen reply unparseable and draft thin",
                        dry)
                if len(fields) < 2:
                    ok = False  # fall through: the draft stands
            if not ok or not text:
                prepared = dict(draft)
                prepared["deepened"] = False
                prepared["note"] = ("Deepen pass failed; the "
                                    "integration draft stands as the "
                                    "prepared disposition.")
                prepared.pop("is_draft", None)
                fields = parse_reply(prepared.get("text", ""))
            asm["pending_prepared"] = prepared
            asm["pending_fields"] = fields
            if not dry:
                asm["spotcheck_job"] = S.sonic_enqueue(
                    CREATOR, "chat",
                    f"chew citation spot-check: pm_steps {tid}",
                    {"prompt": spotcheck_prompt(
                        task, asm, prepared.get("text", "")),
                     "max_tokens": 1200, "temperature": 0.1},
                    source_ref=f"pm_steps:{tid}",
                    priority=QUEUE_PRIORITY)
                asm["stage"] = "spotchecking"
                merge_payload(tid, {"assembly": asm})
            S.log(f"chew deepened: pm_steps {tid} (deepened="
                  f"{prepared.get('deepened')}); citation spot-check "
                  "queued")
            return "deepened"
        if _age(leg.get("sent_at", ""), now) \
                > timedelta(hours=STALE_LEG_HOURS) \
                and leg.get("resends", 0) < MAX_LEG_RESENDS \
                and budget["einstein"] > 0:
            budget["einstein"] -= 1
            draft_text = (p.get("einstein_draft") or {}).get(
                "text", "")
            leg["resends"] = leg.get("resends", 0) + 1
            leg["event_id"] = _dispatch_einstein(
                task, deepen_packet(task, asm, draft_text),
                leg["probe_id"], "deepen", 0, None, dry)
            leg["sent_at"] = now.isoformat(timespec="seconds")
            if not dry:
                merge_payload(tid, {"assembly": asm})
            return "deepen-resent"
        return None

    if stage == "spotchecking":
        status, res = queue_job("sonic", asm.get("spotcheck_job"))
        if status == "failed":
            return _fail_stage(task, asm, "spotchecking",
                               "spot-check job failed", dry)
        if status != "done":
            return None
        text = (res or {}).get("text", "")
        m = re.search(r"VERDICT:\s*(PASS|FAIL)\s*-?\s*(.*)", text,
                      re.S | re.I)
        spot = {"verdict": m.group(1).upper() if m else "UNPARSED",
                "detail": excerpt(m.group(2), 400) if m else
                excerpt(text, 400),
                "checked_at": now.isoformat(timespec="seconds"),
                "checker": "Sonic citation spot-check (packet-"
                           "assembly pipeline)"}
        prepared = asm.get("pending_prepared") or {}
        fields = asm.get("pending_fields") or {}
        prepared["spot_check"] = spot
        # GATE (dig step 6: citations verified BEFORE marking
        # prepared): a FAIL - or a disposition with no parseable
        # fields, which has nothing verifiable in it - is not
        # served. One redo through integration+deepen with the
        # failure attached; a second failure holds the item with
        # the reason on record instead of serving it.
        effective = spot["verdict"] == "PASS" and len(fields) >= 2
        if not effective:
            fails = int(asm.get("spot_failures", 0)) + 1
            asm["spot_failures"] = fails
            reason = (f"citation spot-check {spot['verdict']}: "
                      f"{spot['detail']}" if len(fields) >= 2 else
                      "disposition carried no parseable four-field "
                      "structure - nothing verifiable to serve")
            if fails <= 1:
                asm["redo_note"] = (
                    f"A previous disposition for this item failed "
                    f"its citation spot-check ({reason}). Every "
                    f"factual claim in your rewrite must carry its "
                    f"[source - ref - date] citation from the "
                    f"extracts, and the four fields must all be "
                    f"present.")
                asm.pop("deepen", None)
                asm.pop("spotcheck_job", None)
                asm.pop("pending_prepared", None)
                asm.pop("pending_fields", None)
                asm["stage"] = "integrating"
                if not dry:
                    merge_payload(tid, {"assembly": asm})
                S.log(f"chew spot-check FAILED: pm_steps {tid} "
                      f"({reason[:120]}); redo via integration")
                return "spotcheck-redo"
            asm["stage"] = "held"
            asm["held_reason"] = (f"citation spot-check failed "
                                  f"twice; last: {reason}")
            if not dry:
                merge_payload(tid, {"assembly": asm})
            S.log(f"chew HELD: pm_steps {tid} - {reason[:140]}")
            return "held"
        now_iso = now.isoformat(timespec="seconds")
        prepared["prepared_at"] = now_iso
        asm["stage"] = "prepared"
        asm["prepared_at"] = now_iso
        if not dry:
            merge_payload(tid, {"assembly": asm,
                                "einstein_prepared": prepared})
            flag_decision_queue(tid, prepared.get("gist", ""),
                                now_iso,
                                fields.get("residue_question"),
                                spot=f"{spot['verdict']}"
                                + (f" - {spot['detail']}"
                                   if spot["detail"] else ""))
        S.log(f"chew PREPARED: pm_steps {tid} spot-check "
              f"{spot['verdict']} gist: "
              f"{prepared.get('gist', '')[:90]}")
        return "prepared"

    return None


# ------------------------------------------------------------ run / status

def run(dry=False, only=None):
    try:
        tasks = [as_task(r) for r in load_tasks()]
    except Exception as e:  # DB down = not this cycle; stay quiet
        S.log(f"chew worker: task load failed ({e}); skipping cycle")
        return 0
    if only:
        tasks = [t for t in tasks if t["id"] == only]
    replies = {}
    try:
        replies = load_replies()
    except Exception as e:
        S.log(f"chew worker: reply load failed ({e}); dispatch only")
    budget = {"new": MAX_NEW_ASSEMBLIES_PER_RUN,
              "einstein": MAX_EINSTEIN_PER_RUN}
    actions = {}
    for t in tasks:
        try:
            act = advance(t, replies, budget, dry=dry)
        except Exception as e:
            S.log(f"chew advance failed quietly: pm_steps {t['id']} "
                  f"({e})")
            act = "error"
        if act:
            actions[act] = actions.get(act, 0) + 1
    S.log(f"chew cycle: {len(tasks)} in scope; actions: "
          f"{actions or 'none'}")
    return 0


def status():
    tasks = [as_task(r) for r in load_tasks()]
    counts = {}
    n_prepared = 0
    for t in tasks:
        p = t["payload"]
        prep = p.get("einstein_prepared")
        if prep and int(prep.get("packet_version", 1)) \
                >= PACKET_VERSION:
            n_prepared += 1
            counts["prepared-v4"] = counts.get("prepared-v4", 0) + 1
            continue
        asm = p.get("assembly")
        key = f"assembly:{asm.get('stage')}" if asm else "untouched"
        if prep:
            key = "interim-prepared (re-chew queued)"
        counts[key] = counts.get(key, 0) + 1
    print(f"discussion-chew v{PACKET_VERSION} "
          f"({ASSEMBLY_STANDARD}): {len(tasks)} held discussion "
          f"tasks; {n_prepared} prepared under the new standard")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")
    return 0


def selftest():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    frags = [
        PA.frag("Brian ruled Sonic-only on 2026-12-04.",
                "brian_decisions", "D-1", "2026-12-04",
                "Brian ruling (Q&A register)", "rulings"),
        PA.frag("Second brain fact about the topic.",
                "second_brain", 42, "2026-12-01", "agent-recorded",
                "sb_cluster"),
        PA.frag("Sibling tasks exist on the project.",
                "pm_steps", "siblings", "2026-12-05",
                "ecosystem record", "pm_history"),
    ]
    asm = {"fragments": frags, "absences": [
               {"store": "atlas", "terms": "sonic",
                "note": "no topic nodes"}],
           "conflicts": [], "verified": [],
           "synthesis": {"knows": [1], "constraints": [0],
                         "related": [2],
                         "unknowns": ["whether X holds"],
                         "thinking_assignment": "Weigh A vs B.",
                         "sections": [
                             {"name": "record", "frags": [1, 0]},
                             {"name": "project", "frags": [2]}]},
           "packetized_at": "2026-12-05T00:00:00+00:00"}
    task = {"id": 17299, "step_key": "ecosystem-future-planning-"
            "d99-test", "title": "Test item",
            "payload": {"needs_from_brian": "Decide the test?",
                        "item_text": "detail",
                        "finish_condition": "Brian rules"}}
    pkg = render_package(task, asm)
    for header in ("1. THE QUESTION", "2. WHAT WE KNOW",
                   "3. WHAT WE DON'T KNOW", "4. CONSTRAINTS THAT "
                   "BIND", "5. RELATED FACTS", "6. CONFLICTS ON "
                   "RECORD", "7. THE THINKING ASSIGNMENT"):
        check(f"package carries section '{header[:18]}'",
              header in pkg)
    check("package cites fragments with provenance",
          "[second_brain - 42 - 2026-12-01]" in pkg
          and "NOT ON RECORD: searched atlas" in pkg)
    check("constraints carry the gathered ruling + preamble",
          "Brian ruled Sonic-only" in pkg and "You PREPARE" in pkg
          or "PREPARE; Brian" in pkg)
    sp = section_packet(task, asm, 0,
                        asm["synthesis"]["sections"][0])
    check("section packet is one section of the chain",
          "PACKET 1 of 3" in sp and "SECTION MATERIAL - record"
          in sp)
    asm2 = dict(asm)
    asm2["package"] = pkg
    asm2["section_names"] = ["record", "project"]
    asm2["section_replies"] = {"0": "SETTLED: x", "1": "OPEN: y"}
    ip = integration_packet(task, asm2)
    check("integration packet carries returns + shape, not the "
          "full package",
          "SECTION RETURNS:" in ip and "RESIDUE QUESTION" in ip
          and "PACKAGE - Test item" not in ip)
    dp = deepen_packet(task, asm2, "SETTLED: draft text")
    check("deepen packet attacks the draft, draft first",
          "Attack it" in dp and "SETTLED: draft text" in dp
          and dp.index("SETTLED: draft text")
          < dp.index("WHAT WE KNOW (extract)"))
    syn = parse_synthesis('noise {"knows": [0], "sections": []} tail')
    check("synthesis JSON parses out of prose", syn is not None
          and syn["knows"] == [0])
    sup = supersede_payload({
        "einstein_prepared": {"packet_version": 3, "text": "old",
                              "gist": "g"},
        "einstein_chew": {"status": "prepared"}, "keep": 1})
    check("supersede archives interim, drops live keys",
          "einstein_prepared" not in sup
          and sup["superseded_dispositions"][0]["packet_version"] == 3
          and sup["keep"] == 1)
    check("worker never enqueues as creator 'sonic'",
          CREATOR == "packet-assembly")
    failed = [n for n, ok in checks if not ok]
    print(f"chew worker v4 selftest: "
          f"{len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "run":
        only = None
        if "--only" in argv:
            only = int(argv[argv.index("--only") + 1])
        return run(dry="--dry" in argv, only=only)
    if cmd == "status":
        return status()
    if cmd == "selftest":
        return selftest()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
