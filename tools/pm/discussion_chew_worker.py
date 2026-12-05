#!/usr/bin/env python3
"""Discussion Chew Worker - Einstein pre-chews Brian's held discussion tasks.

Brian (2026-12-05 12:48 CST): "it's nice if reap 150b can chew through
when it can." The ecosystem-future-planning project carries discussion
tasks (pm_steps kind='discussion', status='held_brian') that gate the
project until Brian discusses and plans each one. This worker sends
each unprepared task to Einstein (REAP 150B on gamma) as a standard
feeder packet at FILLER bus priority (2) - chewing never competes with
chat (30/20/10), intake/clerk (5), project work (4), or upkeep (3).
When gamma's reply lands in successbrian_os.outbox as an
inference_result row (the proven road back: verdict_applier.py and
knowledge_return.py consume the same rows), the worker writes the
prepared disposition onto the task's payload (einstein_prepared) and
flags the decision_queue row, so the planning session serves Brian
the item WITH the work already done.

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
MAX_DISPATCH_PER_RUN = 3
STALE_DISPATCH_HOURS = 24   # dispatched, no reply in 24h -> treat as lost, re-chew
FAILED_RETRY_HOURS = 6      # failed pass -> quiet backoff before one re-chew
EXCERPT_BUDGET = 1600       # chars of record excerpt per packet, whole-sentence cut

INSTRUCTIONS = (
    "You are Einstein, the deep-thinking seat of SuccessBrian OS. "
    "Below is one open discussion item held for Brian Lathe's ruling. "
    "Work it against the record excerpt given and reply in exactly "
    "three short sections: SETTLED: (what the record already "
    "establishes), STILL OPEN: (what genuinely remains for Brian to "
    "decide), RECOMMENDED DISPOSITION: (the ruling you recommend and "
    "the planning step that follows it). Be concise - your whole "
    "reply must fit the token budget. You are preparing a draft for "
    "Brian; you do not rule."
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


def resolve_sources(payload):
    """(excerpts, other_names): second-brain sources are fetched and
    excerpted; file/table sources are named (Einstein reasons over
    what it is given - the item text carries their substance)."""
    excerpts, others = [], []
    budget = EXCERPT_BUDGET
    for src in payload.get("sources") or []:
        m = re.match(r"second_brain:(\d+)$", str(src).strip())
        if m and budget > 200:
            row = S.pg_one(
                "SELECT topic, content FROM altair.second_brain "
                "WHERE id = %s", (int(m.group(1)),))
            if row:
                take = excerpt(rowval(row, "content", 1), budget)
                excerpts.append(
                    f"RECORD (second brain #{m.group(1)}, "
                    f"{rowval(row, 'topic', 0)}): {take}")
                budget -= len(take)
            else:
                others.append(str(src))
        else:
            others.append(str(src))
    return excerpts, others


def build_prompt(task, excerpts, others):
    p = task["payload"]
    parts = [INSTRUCTIONS, "", f"ITEM: {task['title']}"]
    if p.get("section"):
        parts.append(f"SECTION: {p['section']}")
    parts.append(f"THE ITEM: {p.get('item_text', '')}")
    if p.get("needs_from_brian"):
        parts.append(f"WHAT IT NEEDS FROM BRIAN: {p['needs_from_brian']}")
    if p.get("finish_condition"):
        parts.append(f"FINISH CONDITION: {p['finish_condition']}")
    for ex in excerpts:
        parts += ["", ex]
    if others:
        parts.append("OTHER SOURCES ON RECORD: " + "; ".join(others))
    return "\n".join(parts)


def gist_of(text):
    """The recommended-disposition section, trimmed - the one-liner
    the decision queue shows; the full text rides the payload."""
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


def flag_decision_queue(step_id, gist, prepared_at):
    S.pg_exec(
        "UPDATE successbrian_os.decision_queue "
        "SET context = context || %s::jsonb, last_seen_at = now(), "
        "updated_at = now() "
        "WHERE source_ref = %s AND status = 'pending'",
        (json.dumps({
            "einstein_prepared": True,
            "prepared_by": "Einstein (REAP 150B, gamma bus) - draft "
                           "disposition, NOT a ruling",
            "prepared_at": prepared_at,
            "prepared_disposition": gist,
        }), f"pm_steps:{step_id}"))


def consume(tasks, dry=False):
    """Write back any replies that landed for in-flight chews."""
    inflight = [t for t in tasks
                if (t["payload"].get("einstein_chew") or {}).get("status")
                == "dispatched"]
    if not inflight:
        return 0
    replies = load_replies()
    done = 0
    for t in inflight:
        chew = t["payload"]["einstein_chew"]
        eid = chew.get("event_id")
        if eid not in replies:
            continue
        ok, text = replies[eid]
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if ok and text:
            gist = gist_of(text)
            if not dry:
                merge_payload(t["id"], {
                    "einstein_chew": {**chew, "status": "prepared",
                                      "prepared_at": now},
                    "einstein_prepared": {
                        "prepared_by": "Einstein (REAP 150B via gamma "
                                       "bus) - draft disposition, NOT "
                                       "a ruling; Brian rules",
                        "prepared_at": now,
                        "event_id": eid,
                        "probe_id": chew.get("probe_id"),
                        "gist": gist,
                        "text": text,
                    }})
                flag_decision_queue(t["id"], gist, now)
            S.log(f"chew prepared: pm_steps {t['id']} "
                  f"(event {eid}) gist: {gist[:90]}")
            done += 1
        else:
            if not dry:
                merge_payload(t["id"], {
                    "einstein_chew": {**chew, "status": "failed_quiet",
                                      "failed_at": now}})
            S.log(f"chew failed quietly: pm_steps {t['id']} "
                  f"(event {eid}); backoff {FAILED_RETRY_HOURS}h")
    return done


def chewable(task, now):
    p = task["payload"]
    if p.get("einstein_prepared"):
        return False
    chew = p.get("einstein_chew") or {}
    status = chew.get("status")
    if status == "dispatched":
        try:
            at = datetime.fromisoformat(chew["dispatched_at"])
        except Exception:
            return True
        return now - at > timedelta(hours=STALE_DISPATCH_HOURS)
    if status == "failed_quiet":
        try:
            at = datetime.fromisoformat(chew["failed_at"])
        except Exception:
            return True
        return now - at > timedelta(hours=FAILED_RETRY_HOURS)
    return True


def dispatch(tasks, dry=False, limit=MAX_DISPATCH_PER_RUN):
    now = datetime.now(timezone.utc)
    sent = 0
    for t in tasks:
        if sent >= limit:
            break
        if not chewable(t, now):
            continue
        prev = t["payload"].get("einstein_chew") or {}
        round_no = int(prev.get("round", 0)) + 1
        probe_id = f"discussion-chew-{t['id']}"
        if round_no > 1:
            probe_id += f"-r{round_no}"
        excerpts, others = resolve_sources(t["payload"])
        prompt = build_prompt(
            {"title": t["title"], "payload": t["payload"]}, excerpts, others)
        packet = S.build_reap_packet(
            prompt, source=SOURCE, probe_id=probe_id,
            item_ref=f"pm_steps:{t['id']}")
        if dry:
            S.log(f"DRY dispatch pm_steps {t['id']} probe {probe_id} "
                  f"prompt {len(prompt)} chars, priority {BUS_PRIORITY}")
            sent += 1
            continue
        event_id = S.dispatch_reap_packet(packet, source=SOURCE,
                                          priority=BUS_PRIORITY)
        merge_payload(t["id"], {
            "einstein_chew": {
                "status": "dispatched", "probe_id": probe_id,
                "event_id": event_id, "round": round_no,
                "priority": BUS_PRIORITY,
                "dispatched_at": now.isoformat(timespec="seconds")}})
        S.log(f"chew dispatched: pm_steps {t['id']} -> bus event "
              f"{event_id} (probe {probe_id}, priority {BUS_PRIORITY})")
        sent += 1
    return sent


def run(dry=False):
    try:
        tasks = [{"id": rowval(r, "id", 0), "step_key": rowval(r, "step_key", 1),
                  "title": rowval(r, "title", 2),
                  "payload": rowval(r, "payload", 3)
                  if not isinstance(rowval(r, "payload", 3), str)
                  else json.loads(rowval(r, "payload", 3))}
                 for r in load_tasks()]
    except Exception as e:  # DB down = not this cycle; stay quiet
        S.log(f"chew worker: task load failed ({e}); skipping cycle")
        return 0
    prepared = consume(tasks, dry=dry)
    sent = dispatch(tasks, dry=dry)
    S.log(f"chew cycle: {len(tasks)} in scope, {prepared} prepared, "
          f"{sent} dispatched")
    return 0


def status():
    tasks = load_tasks()
    n_prepared = n_flight = 0
    for r in tasks:
        p = rowval(r, "payload", 3)
        if isinstance(p, str):
            p = json.loads(p)
        if p.get("einstein_prepared"):
            n_prepared += 1
        elif (p.get("einstein_chew") or {}).get("status") == "dispatched":
            n_flight += 1
    print(f"discussion-chew: {len(tasks)} held discussion tasks in "
          f"scope; {n_prepared} prepared, {n_flight} in flight, "
          f"{len(tasks) - n_prepared - n_flight} untouched")
    return 0


def selftest():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    task = {"title": "Test item - does the thing work",
            "payload": {
                "section": "9. Test", "item_text": "A short item text.",
                "needs_from_brian": "A call.",
                "finish_condition": "Discussed and planned.",
                "sources": ["second_brain:1", "report:~/x/report.md"]}}
    prompt = build_prompt(task, ["RECORD (second brain #1, t): Fact one. "
                                 "Fact two."], ["report:~/x/report.md"])
    check("prompt carries item + sections + excerpt",
          "THE ITEM: A short item text." in prompt
          and "SETTLED" in prompt and "second brain #1" in prompt)
    pkt = S.build_reap_packet(prompt, source="selftest",
                              probe_id="discussion-chew-selftest",
                              item_ref="pm_steps:0")
    check("packet respects the 500-token ceiling",
          pkt["max_tokens"] == S.REAP_MAX_TOKENS == 500)
    check("packet standard + provenance",
          pkt["packet_standard"] == S.REAP_PACKET_STANDARD
          and pkt["item_ref"] == "pm_steps:0")
    sample = ("SETTLED: The record shows X. STILL OPEN: Y remains. "
              "RECOMMENDED DISPOSITION: Rule to keep it, then plan the "
              "build in the January pass.")
    check("gist extracts the recommended disposition",
          gist_of(sample).startswith("Rule to keep it"))
    check("excerpt trims whole-sentence",
          excerpt("One. Two. " + "x" * 500, 20) in ("One. Two.", "One."))
    fake = {"payload": {"einstein_chew": {"status": "dispatched",
                                          "dispatched_at":
                                          datetime.now(timezone.utc)
                                          .isoformat()}}}
    check("fresh dispatch is not re-chewable",
          not chewable(fake, datetime.now(timezone.utc)))
    check("prepared task is not chewable",
          not chewable({"payload": {"einstein_prepared": {"x": 1}}},
                       datetime.now(timezone.utc)))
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
