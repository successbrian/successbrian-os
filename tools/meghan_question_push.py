#!/usr/bin/env python3
"""Meghan heartbeat -> single-topic Telegram question for Brian, filed first.

Brian, 2026-12-16 07:32 CST: "I want meghan's heartbeat to push single
topic questions it has for Brian, into Meghan's telegram -- as well as
file the same question into the ecosystem."

Coded shape (never OpenClaw improvisation):
  1. enqueue() validates CEO scope, renders ONE standalone-clear question,
     hashes it, and FILES BEFORE ANY SEND: second brain (exact read-back),
     Atlas node+edges, PM held_brian talk-list step (permanent number),
     Intel Bridge capture, ecosystem event, Lyra clerk pulse. The same
     question hash travels in the Telegram text.
  2. dispatch() is called by the coded heartbeat. It sends at most one
     unanswered question, max 1/day (Spencer safety default, Brian can
     change; deadline-trigger questions may override the daily cap),
     only inside Brian's known daily-brief windows America/Chicago
     (Mon/Tue 05:30, Wed 08:00, Thu/Fri 06:30, +90 min; Sat/Sun unknown
     = no push; Dec 25-27 protected). Outside window: stays queued.
  3. Sending uses the OpenClaw CLI message door to Meghan's existing
     Telegram direct chat with Brian. Meghan's narrow read doors are
     unchanged; this is code sending a filed question, not a model tool.
  4. Answers: meghan_telegram_wire.py calls capture_answer() when a
     Brian Telegram reply lands. Question -> answered, PM step done,
     answer filed second brain + capture + event + clerk, follow-up
     ask PM step to Altair/Spencer when the question named an owner.

Guardrails in code: CEO money/priorities/audience/income/move/people
only. System health/QA/cron/disk/server topics are rejected (Lyra's
desk). Seed/reference evidence presented as sales/revenue/inventory
is rejected. Every question carries source/date labels
(actual/forecast/stale/unknown), evidence IDs, options, recommendation
with confidence, deadline/trigger, and no-answer consequence.

CLI:
  meghan_question_push.py init
  meghan_question_push.py enqueue --json '<json>'   (or --json-file PATH)
  meghan_question_push.py dispatch [--now ISO] [--dry-run]
  meghan_question_push.py answer --hash H --text T [--simulate]
  meghan_question_push.py release --hash H
  meghan_question_push.py status
  meghan_question_push.py selftest
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402

TZ = ZoneInfo("America/Chicago")
WINDOWS = {0: (5, 30), 1: (5, 30), 2: (8, 0), 3: (6, 30), 4: (6, 30)}
WINDOW_MINUTES = 90
MAX_PER_DAY = 1  # Spencer safety default; Brian can change.
CEO_CATEGORIES = {"money", "priorities", "audience", "income", "move",
                  "people", "strategy"}
HEALTH_WORDS = re.compile(
    r"\b(system health|qa check|qa failure|cron|disk|server|node-zero|"
    r"node zero|alpha load|gateway|heartbeat failure|service down|"
    r"database lock|backup failure)\b", re.I)
SEED_CLAIM = re.compile(r"\b(sales|revenue|inventory|sold|earnings)\b", re.I)
LABELS = {"actual", "forecast", "stale", "unknown", "seed", "reference",
          "scenario", "target", "example"}
SESSIONS_JSON = os.path.expanduser(
    "~/.openclaw/agents/main/sessions/sessions.json")
OPENCLAW_NODE = os.path.expanduser(
    "~/.local/share/fnm/node-versions/v22.22.3/installation/bin/node")
OPENCLAW_JS = os.path.expanduser(
    "~/.local/share/fnm/node-versions/v22.22.3/installation/lib/"
    "node_modules/openclaw/dist/index.js")

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.meghan_brian_questions (
    id bigserial PRIMARY KEY,
    question_hash text NOT NULL UNIQUE,
    topic text NOT NULL,
    question text NOT NULL,
    why_now text NOT NULL,
    context text NOT NULL DEFAULT '',
    options jsonb NOT NULL DEFAULT '[]'::jsonb,
    recommendation text NOT NULL DEFAULT '',
    confidence integer,
    evidence jsonb NOT NULL DEFAULT '[]'::jsonb,
    category text NOT NULL,
    deadline_trigger text NOT NULL DEFAULT '',
    deadline_at timestamptz,
    no_answer text NOT NULL DEFAULT '',
    followup_owner text,
    status text NOT NULL DEFAULT 'queued',
    priority integer NOT NULL DEFAULT 80,
    hold_reason text,
    not_before timestamptz,
    rendered_text text NOT NULL,
    second_brain_id bigint,
    atlas_node_id integer,
    pm_step_id bigint,
    capture_id bigint,
    event_id integer,
    clerk_id bigint,
    telegram_message_id text,
    sent_at timestamptz,
    answered_at timestamptz,
    answer_text text,
    answer_second_brain_id bigint,
    source text NOT NULL DEFAULT 'meghan-heartbeat',
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS meghan_brian_questions_status
    ON successbrian_os.meghan_brian_questions (status, priority DESC, created_at);
"""


def init():
    sbos_common.pg_exec(DDL)
    return True


def question_hash(q):
    basis = "|".join([
        (q.get("topic") or "").strip().lower(),
        (q.get("question") or "").strip().lower()])
    return hashlib.sha256(basis.encode()).hexdigest()[:16]


def validate(q):
    for field in ("topic", "question", "why_now"):
        if not str(q.get(field) or "").strip():
            raise ValueError(f"missing {field}")
    cat = str(q.get("category") or "").strip().lower()
    if cat not in CEO_CATEGORIES:
        raise ValueError(
            f"category {cat!r} not CEO scope {sorted(CEO_CATEGORIES)}; "
            "system health is Lyra's desk")
    blob = " ".join(str(q.get(f) or "") for f in
                    ("topic", "question", "why_now", "context"))
    if HEALTH_WORDS.search(blob):
        raise ValueError("system-health topic rejected: Lyra's desk, "
                         "never Meghan's question to Brian")
    options = q.get("options") or []
    if len(options) < 2:
        raise ValueError("need at least 2 options (one question, many answers)")
    conf = q.get("confidence")
    if conf is None or not (0 <= int(conf) <= 100):
        raise ValueError("confidence 0-100 required")
    evidence = q.get("evidence") or []
    if not evidence:
        raise ValueError("evidence with IDs and labels required")
    for ev in evidence:
        label = str(ev.get("label") or "").strip().lower()
        if label not in LABELS:
            raise ValueError(f"evidence label {label!r} not in {sorted(LABELS)}")
        if not str(ev.get("id") or "").strip():
            raise ValueError("every evidence item needs an ID")
        if label in ("seed", "reference", "example") and SEED_CLAIM.search(blob):
            raise ValueError(
                "seed/reference evidence presented as sales/revenue/"
                "inventory rejected (Dec 14 guardrail)")
    if not str(q.get("no_answer") or "").strip():
        raise ValueError("no_answer consequence required")
    return True


def render(q, qhash, pm_step_id=None):
    lines = [
        f"Meghan question for Brian [{qhash}]",
        f"Topic: {q['topic']}",
        f"Why now: {q['why_now']}",
    ]
    if q.get("context"):
        lines.append(f"Context: {q['context']}")
    lines.append(f"Question: {q['question']}")
    lines.append("Options:")
    for i, opt in enumerate(q.get("options") or [], 1):
        if isinstance(opt, dict):
            c = opt.get("confidence")
            suffix = f" ({c}% confident)" if c is not None else ""
            lines.append(f"{i}. {opt.get('text','')}{suffix}")
        else:
            lines.append(f"{i}. {opt}")
    if q.get("recommendation"):
        lines.append(f"Meghan recommendation: {q['recommendation']} "
                     f"({q.get('confidence')}% confident)")
    ev = "; ".join(
        f"{e.get('label')} {e.get('id')} {e.get('date','')}".strip()
        for e in (q.get("evidence") or []))
    lines.append(f"Evidence: {ev}")
    if q.get("deadline_trigger"):
        lines.append(f"Deadline/trigger: {q['deadline_trigger']}")
    lines.append(f"If no answer: {q['no_answer']}")
    if pm_step_id:
        lines.append(f"Talk list #{pm_step_id} · filed in ecosystem "
                     f"before this push · reply here and it writes back.")
    else:
        lines.append("Filed in ecosystem before this push · reply here "
                     "and it writes back.")
    return "\n".join(lines)


def _clerk(message, metrics):
    return sbos_common.pg_one(
        """INSERT INTO successbrian_os.clerk_checkins
             (source, message, tasks_created, queue_depth, metrics,
              captures_in, board_filed, sent_altair, bounced, filed_kept,
              rechecks_sent)
           VALUES ('meghan-question-push', %s, NULL, NULL, %s::jsonb,
                   0,0,0,0,0,0) RETURNING id""",
        (message, json.dumps(metrics)))


def enqueue(q, status="queued", hold_reason=None, source="meghan-heartbeat"):
    """Validate, dedupe, file everywhere, then queue. Never sends."""
    init()
    validate(q)
    qhash = question_hash(q)
    existing = sbos_common.pg_rows(
        "SELECT id, status, second_brain_id, atlas_node_id, pm_step_id, "
        "capture_id, event_id FROM successbrian_os.meghan_brian_questions "
        "WHERE question_hash=%s", (qhash,))
    if existing:
        r = existing[0]
        return {"question_hash": qhash, "duplicate": True, "id": r[0],
                "status": r[1], "second_brain_id": r[2],
                "atlas_node_id": r[3], "pm_step_id": r[4],
                "capture_id": r[5], "event_id": r[6]}
    if status not in ("queued", "held"):
        raise ValueError("enqueue status must be queued or held")
    rendered = render(q, qhash)
    row_id = sbos_common.pg_one(
        """INSERT INTO successbrian_os.meghan_brian_questions
             (question_hash, topic, question, why_now, context, options,
              recommendation, confidence, evidence, category,
              deadline_trigger, deadline_at, no_answer, followup_owner,
              status, priority, hold_reason, not_before, rendered_text, source)
           VALUES (%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,
                   %s,%s,%s,%s,%s,%s) RETURNING id""",
        (qhash, q["topic"], q["question"], q["why_now"],
         q.get("context", ""), json.dumps(q.get("options") or []),
         q.get("recommendation", ""), int(q["confidence"]),
         json.dumps(q.get("evidence") or []), q["category"].lower(),
         q.get("deadline_trigger", ""), q.get("deadline_at"), q["no_answer"],
         q.get("followup_owner"), status, int(q.get("priority", 80)),
         hold_reason, q.get("not_before"), rendered, source))
    sb_content = (rendered + "\n\n[meghan-brian-question hash=" + qhash +
                  " status=" + status + " source=" + source +
                  " filed-before-send=true]\n" +
                  json.dumps(q, default=str, sort_keys=True))
    sb_id = sbos_common.pg_one(
        """INSERT INTO altair.second_brain
             (topic, category, content, confidence, source, verification,
              expires_at, tags)
           VALUES (%s,'decision',%s,'high','meghan-question-push',
                   'meghan_question_push.py file-before-send, exact read-back',
                   now() + interval '365 days',
                   ARRAY['meghan','telegram','brian-question'])
           RETURNING id""",
        (f"Meghan question for Brian: {q['topic']}"[:200], sb_content))
    back = sbos_common.pg_one(
        "SELECT content FROM altair.second_brain WHERE id=%s", (sb_id,))
    if back != sb_content:
        raise RuntimeError(f"second brain read-back mismatch id={sb_id}")
    node_key = f"question:meghan/{qhash}"
    atlas_id = sbos_common.pg_one(
        """INSERT INTO atlas.nodes
             (node_key, node_type, name, status, details, summary)
           VALUES (%s,'meghan_question',%s,%s,%s::jsonb,%s)
           ON CONFLICT (node_key) DO UPDATE SET status=EXCLUDED.status,
             details=EXCLUDED.details, summary=EXCLUDED.summary,
             updated_at=now()
           RETURNING id""",
        (node_key, f"Meghan question: {q['topic']}"[:200], status,
         json.dumps({"question_hash": qhash, "second_brain_id": sb_id,
                     "category": q["category"], "confidence": q["confidence"],
                     "hold_reason": hold_reason}),
         q["question"][:500]))
    for to_key, edge in (("sys:meghan", "about"),
                         ("sys:meghan-telegram-doors", "uses"),
                         ("rule:spencer-files-brian-discussion-for-meghan",
                          "supports")):
        exists = sbos_common.pg_one(
            "SELECT id FROM atlas.edges WHERE from_node=%s AND to_node=%s "
            "AND edge_type=%s", (node_key, to_key, edge))
        if not exists and sbos_common.pg_one(
                "SELECT id FROM atlas.nodes WHERE node_key=%s", (to_key,)):
            sbos_common.pg_exec(
                "INSERT INTO atlas.edges (from_node,to_node,edge_type,notes) "
                "VALUES (%s,%s,%s,%s)",
                (node_key, to_key, edge,
                 f"meghan question {qhash} filed before send"))
    if q.get("atlas_goal_key"):
        gk = q["atlas_goal_key"]
        if sbos_common.pg_one(
                "SELECT id FROM atlas.nodes WHERE node_key=%s", (gk,)):
            if not sbos_common.pg_one(
                    "SELECT id FROM atlas.edges WHERE from_node=%s AND "
                    "to_node=%s AND edge_type='about'", (node_key, gk)):
                sbos_common.pg_exec(
                    "INSERT INTO atlas.edges (from_node,to_node,edge_type,notes) "
                    "VALUES (%s,%s,'about',%s)",
                    (node_key, gk, f"meghan question {qhash}"))
    pm_id = sbos_common.pg_one(
        """INSERT INTO successbrian_os.pm_steps
             (step_key, title, kind, source, origin, status, priority,
              actor, payload)
           VALUES (%s,%s,'discussion','meghan-question-push','system',
                   'held_brian',%s,'meghan',%s::jsonb)
           ON CONFLICT (step_key) DO UPDATE SET title=EXCLUDED.title
           RETURNING id""",
        (f"meghan-question-{qhash}",
         f"Meghan question for Brian: {q['topic']}"[:200],
         int(q.get("priority", 80)),
         json.dumps({"kind": "meghan_brian_question",
                     "question_hash": qhash, "second_brain_id": sb_id,
                     "atlas_node_id": atlas_id, "status": status,
                     "hold_reason": hold_reason,
                     "needs_from_brian": q["question"]})))
    rendered = render(q, qhash, pm_step_id=pm_id)
    cap_id = sbos_common.pg_one(
        """INSERT INTO atlas.scattered_captures
             (title, raw_text, context, status, depth)
           VALUES (%s,%s,%s,'triaged','brian_decision') RETURNING id""",
        (f"Meghan question for Brian: {q['topic']}"[:200], rendered,
         f"question_hash={qhash}; second_brain={sb_id}; atlas={atlas_id}; "
         f"pm_step={pm_id}; status={status}"))
    event_id = sbos_common.pg_one(
        """INSERT INTO successbrian_os.ecosystem_events
             (event_type, source_plugin, project_ref, title, detail)
           VALUES ('meghan_question_filed','meghan-question-push',%s,%s,%s)
           RETURNING id""",
        (node_key, f"Meghan question filed: {q['topic']}"[:200],
         f"hash={qhash} status={status} second_brain={sb_id} "
         f"atlas={atlas_id} pm={pm_id} capture={cap_id}"))
    clerk_id = _clerk(
        f"hi lyra, meghan question {qhash} filed before send, status={status}, "
        f"talk list #{pm_id}",
        {"kind": "meghan_brian_question_filed", "question_hash": qhash,
         "status": status, "second_brain_id": sb_id, "pm_step_id": pm_id})
    sbos_common.pg_exec(
        """UPDATE successbrian_os.meghan_brian_questions
           SET rendered_text=%s, second_brain_id=%s, atlas_node_id=%s,
               pm_step_id=%s, capture_id=%s, event_id=%s, clerk_id=%s,
               updated_at=now() WHERE id=%s""",
        (rendered, sb_id, atlas_id, pm_id, cap_id, event_id, clerk_id, row_id))
    return {"question_hash": qhash, "duplicate": False, "id": row_id,
            "status": status, "second_brain_id": sb_id,
            "atlas_node_id": atlas_id, "pm_step_id": pm_id,
            "capture_id": cap_id, "event_id": event_id, "clerk_id": clerk_id}


def in_window(now=None):
    now = now or datetime.now(TZ)
    if now.tzinfo is None:
        now = now.replace(tzinfo=TZ)
    now = now.astimezone(TZ)
    if (now.month, now.day) in ((12, 25), (12, 26), (12, 27)):
        return False, "Christmas Dec 25-27 protected"
    win = WINDOWS.get(now.weekday())
    if not win:
        return False, "Sat/Sun window unknown on record: no push"
    start = now.replace(hour=win[0], minute=win[1], second=0, microsecond=0)
    end = start + timedelta(minutes=WINDOW_MINUTES)
    if start <= now <= end:
        return True, f"inside {start:%a %H:%M}-{end:%H:%M} America/Chicago"
    return False, f"outside window {start:%a %H:%M}-{end:%H:%M} America/Chicago"


def telegram_target():
    with open(SESSIONS_JSON) as f:
        sessions = json.load(f)
    for key in sessions:
        m = re.match(r"agent:main:telegram:[^:]+:direct:(\d+)$", key)
        if m:
            return m.group(1)
    raise RuntimeError("no Meghan Telegram direct session found")


def send_telegram(text, dry_run=False):
    cmd = [OPENCLAW_NODE, OPENCLAW_JS, "message", "send",
           "--channel", "telegram", "--target", telegram_target(),
           "--message", text, "--json"]
    if dry_run:
        cmd.append("--dry-run")
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        raise RuntimeError(f"openclaw message send failed: "
                           f"{(out.stderr or out.stdout)[:400]}")
    msg_id = None
    try:
        data = json.loads(out.stdout)
        msg_id = str(data.get("messageId") or data.get("id") or
                     (data.get("result") or {}).get("messageId") or "") or None
    except Exception:
        pass
    return {"dry_run": dry_run, "telegram_message_id": msg_id,
            "stdout_head": out.stdout[:300]}


def dispatch(now=None, dry_run=False):
    init()
    now = now or datetime.now(TZ)
    if now.tzinfo is None:
        now = now.replace(tzinfo=TZ)
    expired = sbos_common.pg_exec(
        """UPDATE successbrian_os.meghan_brian_questions
           SET status='expired', updated_at=now()
           WHERE status='sent' AND deadline_at IS NOT NULL
             AND deadline_at < %s""", (now,))
    unanswered = sbos_common.pg_rows(
        "SELECT question_hash, pm_step_id FROM "
        "successbrian_os.meghan_brian_questions WHERE status='sent' "
        "ORDER BY sent_at LIMIT 1")
    if unanswered:
        return {"sent": False, "reason": "one unanswered Meghan question "
                f"already out [{unanswered[0][0]}] talk list "
                f"#{unanswered[0][1]}; no nagging duplicate",
                "expired": expired}
    ok, why = in_window(now)
    if not ok:
        return {"sent": False, "reason": why, "expired": expired}
    sent_today = sbos_common.pg_one(
        """SELECT count(*) FROM successbrian_os.meghan_brian_questions
           WHERE sent_at IS NOT NULL
             AND (sent_at AT TIME ZONE 'America/Chicago')::date =
                 (%s AT TIME ZONE 'America/Chicago')::date""", (now,))
    rows = sbos_common.pg_rows(
        """SELECT id, question_hash, rendered_text, deadline_at
           FROM successbrian_os.meghan_brian_questions
           WHERE status='queued'
             AND (not_before IS NULL OR not_before <= %s)
           ORDER BY priority DESC, created_at LIMIT 1""", (now,))
    if not rows:
        return {"sent": False, "reason": "queue empty or all held/not-before",
                "expired": expired}
    row_id, qhash, text, deadline_at = rows[0]
    deadline_override = bool(
        deadline_at and deadline_at <= now + timedelta(hours=24))
    if sent_today >= MAX_PER_DAY and not deadline_override:
        return {"sent": False, "reason": f"rate cap {MAX_PER_DAY}/day "
                "(Spencer safety default) reached", "expired": expired}
    result = send_telegram(text, dry_run=dry_run)
    if dry_run:
        return {"sent": False, "dry_run": True, "question_hash": qhash,
                "reason": why, "send": result, "expired": expired}
    sbos_common.pg_exec(
        """UPDATE successbrian_os.meghan_brian_questions
           SET status='sent', sent_at=now(), telegram_message_id=%s,
               updated_at=now() WHERE id=%s""",
        (result.get("telegram_message_id"), row_id))
    sbos_common.pg_exec(
        "UPDATE atlas.nodes SET status='sent', updated_at=now() "
        "WHERE node_key=%s", (f"question:meghan/{qhash}",))
    clerk_id = _clerk(
        f"hi lyra, meghan question {qhash} pushed to Telegram in window",
        {"kind": "meghan_brian_question_sent", "question_hash": qhash,
         "telegram_message_id": result.get("telegram_message_id")})
    return {"sent": True, "question_hash": qhash, "reason": why,
            "telegram_message_id": result.get("telegram_message_id"),
            "clerk_id": clerk_id, "expired": expired}


def capture_answer(qhash, answer_text, simulate=False):
    init()
    rows = sbos_common.pg_rows(
        """SELECT id, topic, status, pm_step_id, followup_owner,
                  answer_second_brain_id
           FROM successbrian_os.meghan_brian_questions
           WHERE question_hash=%s""", (qhash,))
    if not rows:
        return {"answered": False, "reason": f"unknown hash {qhash}"}
    row_id, topic, status, pm_id, owner, answer_sb_id = rows[0]
    if status == "answered":
        return {"answered": True, "duplicate": True, "question_hash": qhash,
                "answer_second_brain_id": answer_sb_id}
    content = (f"Brian answer to Meghan question [{qhash}] "
               f"topic={topic}\n\n{answer_text}\n\n"
               f"[meghan-brian-question-answer hash={qhash} "
               f"simulate={simulate}]")
    sb_id = sbos_common.pg_one(
        """INSERT INTO altair.second_brain
             (topic, category, content, confidence, source, verification,
              expires_at, tags)
           VALUES (%s,'decision',%s,'high','meghan-question-push',
                   'telegram wire answer capture, exact read-back',
                   now() + interval '365 days',
                   ARRAY['meghan','telegram','brian-answer'])
           RETURNING id""",
        (f"Brian answer: Meghan question {topic}"[:200], content))
    if sbos_common.pg_one(
            "SELECT content FROM altair.second_brain WHERE id=%s",
            (sb_id,)) != content:
        raise RuntimeError("answer second brain read-back mismatch")
    cap_id = sbos_common.pg_one(
        """INSERT INTO atlas.scattered_captures
             (title, raw_text, context, status, depth)
           VALUES (%s,%s,%s,'triaged','brian_decision') RETURNING id""",
        (f"Brian answer: Meghan question {topic}"[:200], content,
         f"question_hash={qhash}; answer_second_brain={sb_id}"))
    event_id = sbos_common.pg_one(
        """INSERT INTO successbrian_os.ecosystem_events
             (event_type, source_plugin, project_ref, title, detail)
           VALUES ('meghan_question_answered','meghan-question-push',%s,%s,%s)
           RETURNING id""",
        (f"question:meghan/{qhash}",
         f"Meghan question answered: {topic}"[:200],
         f"hash={qhash} answer_second_brain={sb_id} capture={cap_id} "
         f"simulate={simulate}"))
    sbos_common.pg_exec(
        """UPDATE successbrian_os.meghan_brian_questions
           SET status='answered', answered_at=now(), answer_text=%s,
               answer_second_brain_id=%s, updated_at=now() WHERE id=%s""",
        (answer_text, sb_id, row_id))
    if pm_id:
        sbos_common.pg_exec(
            """UPDATE successbrian_os.pm_steps
               SET status='done', finished_at=now(),
                   result=%s::jsonb, updated_at=now() WHERE id=%s""",
            (json.dumps({"answer": answer_text[:1000],
                         "answer_second_brain_id": sb_id,
                         "simulate": simulate}), pm_id))
    sbos_common.pg_exec(
        "UPDATE atlas.nodes SET status='answered', updated_at=now() "
        "WHERE node_key=%s", (f"question:meghan/{qhash}",))
    followup_pm = None
    if owner in ("altair", "spencer", "both"):
        owners = ["altair", "spencer"] if owner == "both" else [owner]
        for ow in owners:
            followup_pm = sbos_common.pg_one(
                """INSERT INTO successbrian_os.pm_steps
                     (step_key, title, kind, source, origin, status,
                      priority, actor, payload)
                   VALUES (%s,%s,'discussion','meghan-question-push',
                           'system','queued',80,%s,%s::jsonb)
                   ON CONFLICT (step_key) DO UPDATE SET title=EXCLUDED.title
                   RETURNING id""",
                (f"meghan-question-{qhash}-followup-{ow}",
                 f"Meghan question follow-up ({ow}): {topic}"[:200], ow,
                 json.dumps({"kind": "meghan_question_followup",
                             "question_hash": qhash,
                             "answer": answer_text[:1000],
                             "answer_second_brain_id": sb_id})))
    clerk_id = _clerk(
        f"hi lyra, meghan question {qhash} answered, write-back landed",
        {"kind": "meghan_brian_question_answered", "question_hash": qhash,
         "answer_second_brain_id": sb_id, "simulate": simulate})
    return {"answered": True, "question_hash": qhash,
            "answer_second_brain_id": sb_id, "capture_id": cap_id,
            "event_id": event_id, "clerk_id": clerk_id,
            "followup_pm_step_id": followup_pm}


def capture_from_wire(brian_text, meghan_text="", exchange_ts=None):
    init()
    blob = f"{brian_text}\n{meghan_text}"
    m = re.search(r"\[([0-9a-f]{16})\]", blob)
    if m:
        return capture_answer(m.group(1), brian_text)
    rows = sbos_common.pg_rows(
        """SELECT question_hash FROM successbrian_os.meghan_brian_questions
           WHERE status='sent' ORDER BY sent_at LIMIT 1""")
    if rows and brian_text.strip():
        return capture_answer(rows[0][0], brian_text)
    return {"answered": False, "reason": "no sent Meghan question"}


def release(qhash):
    init()
    n = sbos_common.pg_exec(
        """UPDATE successbrian_os.meghan_brian_questions
           SET status='queued', hold_reason=NULL, updated_at=now()
           WHERE question_hash=%s AND status='held'""", (qhash,))
    if n:
        sbos_common.pg_exec(
            "UPDATE atlas.nodes SET status='queued', updated_at=now() "
            "WHERE node_key=%s", (f"question:meghan/{qhash}",))
    return {"released": bool(n), "question_hash": qhash}


def status():
    init()
    rows = sbos_common.pg_rows(
        """SELECT status, count(*) FROM successbrian_os.meghan_brian_questions
           GROUP BY status ORDER BY status""")
    nxt = sbos_common.pg_rows(
        """SELECT question_hash, topic, status, pm_step_id, hold_reason
           FROM successbrian_os.meghan_brian_questions
           WHERE status IN ('queued','held','sent')
           ORDER BY priority DESC, created_at LIMIT 5""")
    return {"counts": dict(rows), "open": [
        {"hash": r[0], "topic": r[1], "status": r[2],
         "pm_step_id": r[3], "hold_reason": r[4]} for r in nxt],
        "window_now": in_window()}


def selftest():
    init()
    for bad, why in (
            ({"topic": "Alpha disk", "question": "Fix disk?",
              "why_now": "x", "category": "priorities",
              "options": ["a", "b"], "confidence": 90,
              "evidence": [{"id": "x", "label": "actual"}],
              "no_answer": "x"}, "health"),
            ({"topic": "Appliance sales", "question": "Scale sales?",
              "why_now": "seed rows show revenue", "category": "money",
              "options": ["a", "b"], "confidence": 90,
              "evidence": [{"id": "money_flow", "label": "seed"}],
              "no_answer": "x"}, "seed")):
        try:
            validate(bad)
            raise AssertionError(f"{why} question was not denied")
        except ValueError:
            pass
    assert not in_window(datetime(2026, 12, 19, 8, 0, tzinfo=TZ))[0]
    assert not in_window(datetime(2026, 12, 25, 8, 0, tzinfo=TZ))[0]
    assert not in_window(datetime(2026, 12, 16, 2, 0, tzinfo=TZ))[0]
    assert in_window(datetime(2026, 12, 16, 8, 15, tzinfo=TZ))[0]
    q = {"topic": "SYNTHETIC TEST Meghan question push 2026-12-16",
         "question": "Does the single-question push shape work?",
         "why_now": "Brian ruled heartbeat pushes one topic question, "
                    "filed in ecosystem first (2026-12-16 07:32 CST).",
         "context": "Synthetic test only. No Telegram message to Brian.",
         "options": [{"text": "Shape works", "confidence": 95},
                     {"text": "Shape needs change", "confidence": 5}],
         "recommendation": "Shape works", "confidence": 95,
         "evidence": [{"id": "second_brain:111011", "label": "actual",
                       "date": "2026-12-16"}],
         "category": "priorities",
         "deadline_trigger": "test only",
         "no_answer": "test row stays queued; nothing sends.",
         "followup_owner": "spencer", "priority": 10}
    first = enqueue(q, status="held",
                    hold_reason="synthetic selftest; never send",
                    source="meghan-question-push-selftest")
    second = enqueue(q, status="held",
                     hold_reason="synthetic selftest; never send",
                     source="meghan-question-push-selftest")
    assert second["duplicate"] and second["id"] == first["id"], (first, second)
    out = dispatch(now=datetime(2026, 12, 19, 8, 0, tzinfo=TZ))
    assert not out["sent"], out
    ans = capture_answer(first["question_hash"],
                         "SYNTHETIC simulated answer: shape works.",
                         simulate=True)
    assert ans["answered"], ans
    print("MEGHAN_QUESTION_PUSH_SELFTEST_OK "
          f"hash={first['question_hash']} sb={first['second_brain_id']} "
          f"atlas={first['atlas_node_id']} pm={first['pm_step_id']} "
          f"capture={first['capture_id']} event={first['event_id']} "
          f"answer_sb={ans['answer_second_brain_id']} "
          "denied=health,seed outside_window=queued dedupe=ok")
    return True


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    e = sub.add_parser("enqueue")
    e.add_argument("--json")
    e.add_argument("--json-file")
    e.add_argument("--held", action="store_true")
    e.add_argument("--hold-reason")
    d = sub.add_parser("dispatch")
    d.add_argument("--now")
    d.add_argument("--dry-run", action="store_true")
    a = sub.add_parser("answer")
    a.add_argument("--hash", required=True)
    a.add_argument("--text", required=True)
    a.add_argument("--simulate", action="store_true")
    r = sub.add_parser("release")
    r.add_argument("--hash", required=True)
    sub.add_parser("status")
    sub.add_parser("selftest")
    args = p.parse_args(argv)
    if args.cmd == "init":
        init(); print(json.dumps({"init": True}))
    elif args.cmd == "enqueue":
        raw = open(args.json_file).read() if args.json_file else args.json
        q = json.loads(raw)
        print(json.dumps(enqueue(
            q, status="held" if args.held else "queued",
            hold_reason=args.hold_reason), default=str))
    elif args.cmd == "dispatch":
        now = datetime.fromisoformat(args.now) if args.now else None
        print(json.dumps(dispatch(now=now, dry_run=args.dry_run),
                         default=str))
    elif args.cmd == "answer":
        print(json.dumps(capture_answer(args.hash, args.text,
                                        simulate=args.simulate), default=str))
    elif args.cmd == "release":
        print(json.dumps(release(args.hash), default=str))
    elif args.cmd == "status":
        print(json.dumps(status(), default=str))
    else:
        selftest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
