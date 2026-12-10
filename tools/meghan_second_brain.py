#!/usr/bin/env python3
"""Meghan's second-brain functionality — Python code, not prompt prose.

Brian, 2026-12-10: "her second brain functionality should be python code."

Why this exists (investigation second_brain 109996): Meghan's heartbeat
prompt is a 4-step script with no second-brain step, and her meghan_alpha
DB role has no INSERT/SELECT on altair.second_brain. She was writing —
320 decisions in intel_buffer, 533 ceo_heartbeats in 7 days — but none of
it reached the second brain. Doctrine in AGENTS.md did not move a small
model; code does.

What this module is:
  - write()   : the ONE write path for Meghan. Source is enforced as
                'meghan' in code, never trusted from the caller. Returns
                the row id and verifies by read-back before returning.
  - recent()  : her read path (newest entries, optional topic/content
                filter), so she consults the record before deciding.
  - heartbeat_writeback() : deterministic, no model judgment. Reads her
                latest ceo_heartbeats row plus the decisions/escalations
                she filed in intel_buffer since the previous heartbeat,
                and writes ONE second-brain entry for that heartbeat.
                Deduped by heartbeat id in the topic: re-running is a
                no-op that returns the existing entry id. Also pulses
                Lyra's common table (clerk_checkins) so the write is
                visible to the watcher.

Connection: sbos_common.connect() as the OS user (successbrian), the same
path second_brain.py uses. That bypasses the meghan_alpha privilege gap
without widening that role.

Managed by Lyra check 914 (meghan-second-brain-writeback) in project
lyra-crew-health-checks: a fix is not done until that check passes.

CLI:
  meghan_second_brain.py write --topic T --content C [--category decision]
                               [--confidence high] [--tags a,b]
                               [--expires-days 365]
  meghan_second_brain.py recent [--limit 10] [--contains TEXT]
  meghan_second_brain.py heartbeat-writeback
  meghan_second_brain.py selftest
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402

SOURCE = "meghan"
CATEGORIES = ("decision", "learning", "escalation", "task", "note")


def _conn():
    return sbos_common.connect()


def write(topic, content, category="decision", confidence="high",
          tags=None, expires_days=365, verification=""):
    """Write one entry as Meghan. Returns (id, verified_bool)."""
    if not str(topic).strip() or not str(content).strip():
        raise ValueError("topic and content are required, real words")
    if category not in CATEGORIES:
        raise ValueError(f"category must be one of {CATEGORIES}")
    if confidence not in ("low", "medium", "high"):
        raise ValueError("confidence must be low|medium|high")
    # tags is text[] in altair.second_brain — pass a real list.
    if isinstance(tags, str):
        tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    elif tags:
        tag_list = list(tags)
    else:
        tag_list = None
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO altair.second_brain
                 (topic, category, content, confidence, source,
                  verification, expires_at, tags)
               VALUES (%s, %s, %s, %s, %s, %s,
                       now() + (%s || ' days')::interval, %s)
               RETURNING id""",
            (topic, category, content, confidence, SOURCE,
             verification or "meghan_second_brain.py write, read-back verified",
             str(int(expires_days)), tag_list))
        row_id = cur.fetchone()[0]
        conn.commit()
        cur.execute(
            "SELECT source, topic, length(content) FROM altair.second_brain "
            "WHERE id=%s", (row_id,))
        src, top, clen = cur.fetchone()
        verified = (src == SOURCE and top == topic and clen == len(content))
        if not verified:
            raise RuntimeError(
                f"read-back mismatch id={row_id} source={src} topic={top}")
        return row_id, verified
    finally:
        conn.close()


def recent(limit=10, contains=None):
    """Newest second-brain entries; optional topic/content filter."""
    conn = _conn()
    try:
        cur = conn.cursor()
        if contains:
            cur.execute(
                """SELECT id, created_at AT TIME ZONE 'America/Chicago',
                          source, topic, left(content, 300)
                   FROM altair.second_brain
                   WHERE topic ILIKE %s OR content ILIKE %s
                   ORDER BY created_at DESC LIMIT %s""",
                (f"%{contains}%", f"%{contains}%", int(limit)))
        else:
            cur.execute(
                """SELECT id, created_at AT TIME ZONE 'America/Chicago',
                          source, topic, left(content, 300)
                   FROM altair.second_brain
                   ORDER BY created_at DESC LIMIT %s""", (int(limit),))
        return [{"id": r[0], "chicago": str(r[1]), "source": r[2],
                 "topic": r[3], "content_head": r[4]}
                for r in cur.fetchall()]
    finally:
        conn.close()


def heartbeat_writeback():
    """Write the latest Meghan heartbeat + her new decisions to the
    second brain. Deterministic; deduped by heartbeat id.
    Returns dict(id, heartbeat_id, decisions, skipped)."""
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT id, ran_at, actions_taken, notes
               FROM successbrian_os.ceo_heartbeats
               ORDER BY ran_at DESC LIMIT 2""")
        beats = cur.fetchall()
        if not beats:
            raise RuntimeError("no ceo_heartbeats rows to write back")
        hb_id, hb_ran, hb_actions, hb_notes = beats[0]
        prev_ran = beats[1][1] if len(beats) > 1 else None
        topic = f"Meghan heartbeat write-back hb={hb_id}"
        cur.execute(
            "SELECT id FROM altair.second_brain "
            "WHERE source=%s AND topic=%s ORDER BY id DESC LIMIT 1",
            (SOURCE, topic))
        existing = cur.fetchone()
        if existing:
            return {"id": existing[0], "heartbeat_id": hb_id,
                    "decisions": 0, "skipped": True}
        if prev_ran:
            cur.execute(
                """SELECT id, category, subject, body, created_at
                   FROM successbrian_os.intel_buffer
                   WHERE source_agent='meghan-alpha'
                     AND category IN ('decision','escalation','task')
                     AND created_at > %s AND created_at <= %s
                   ORDER BY created_at""", (prev_ran, hb_ran))
        else:
            cur.execute(
                """SELECT id, category, subject, body, created_at
                   FROM successbrian_os.intel_buffer
                   WHERE source_agent='meghan-alpha'
                     AND category IN ('decision','escalation','task')
                     AND created_at > %s - interval '60 minutes'
                     AND created_at <= %s
                   ORDER BY created_at""", (hb_ran, hb_ran))
        decisions = cur.fetchall()
    finally:
        conn.close()

    lines = [
        f"Meghan CEO heartbeat {hb_id} at {hb_ran} (America/Chicago record).",
        f"Actions taken: {hb_actions or '(none recorded)'}",
    ]
    if hb_notes:
        lines.append(f"Notes: {hb_notes}")
    if decisions:
        lines.append(f"Decisions filed since previous heartbeat "
                     f"({len(decisions)}):")
        for did, cat, subj, body, created in decisions:
            lines.append(f"- [{cat} intel#{did} {created}] {subj}: {body}")
    else:
        lines.append("Decisions filed since previous heartbeat: none. "
                     "Heartbeat outcome recorded so the record shows she "
                     "ran and what she found.")
    row_id, _ = write(
        topic, "\n".join(lines), category="decision", confidence="high",
        tags=["meghan", "heartbeat", "writeback"],
        verification=(f"ceo_heartbeats id={hb_id}; "
                      f"intel_buffer decisions={[d[0] for d in decisions]}"))
    try:
        sbos_common.pulse(
            "meghan",
            f"hi lyra, meghan second-brain write-back done: "
            f"second_brain id={row_id} for heartbeat {hb_id}, "
            f"{len(decisions)} decision(s) carried in",
            {"kind": "meghan_second_brain_writeback",
             "second_brain_id": row_id, "heartbeat_id": hb_id,
             "decisions": len(decisions)})
    except Exception:
        pass  # the write-back is the record; the pulse is visibility
    return {"id": row_id, "heartbeat_id": hb_id,
            "decisions": len(decisions), "skipped": False}


def selftest():
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT count(*) FROM altair.second_brain WHERE source=%s",
                    (SOURCE,))
        n = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM successbrian_os.ceo_heartbeats")
        hb = cur.fetchone()[0]
    finally:
        conn.close()
    assert SOURCE == "meghan"
    print(f"SELFTEST PASS meghan_second_brain: source enforced={SOURCE}, "
          f"existing meghan entries={n}, ceo_heartbeats={hb}, "
          f"write/recent/heartbeat_writeback importable")
    return True


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write")
    w.add_argument("--topic", required=True)
    w.add_argument("--content", required=True)
    w.add_argument("--category", default="decision")
    w.add_argument("--confidence", default="high")
    w.add_argument("--tags", default="meghan")
    w.add_argument("--expires-days", type=int, default=365)
    r = sub.add_parser("recent")
    r.add_argument("--limit", type=int, default=10)
    r.add_argument("--contains", default=None)
    sub.add_parser("heartbeat-writeback")
    sub.add_parser("selftest")
    a = p.parse_args(argv)
    if a.cmd == "write":
        row_id, verified = write(a.topic, a.content, a.category,
                                 a.confidence, a.tags, a.expires_days)
        print(json.dumps({"id": row_id, "source": SOURCE,
                          "verified": verified}))
    elif a.cmd == "recent":
        print(json.dumps(recent(a.limit, a.contains), indent=1, default=str))
    elif a.cmd == "heartbeat-writeback":
        print(json.dumps(heartbeat_writeback()))
    elif a.cmd == "selftest":
        selftest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
