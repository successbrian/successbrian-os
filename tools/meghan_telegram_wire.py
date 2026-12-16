#!/usr/bin/env python3
"""Meghan Telegram wire — her Telegram decisions land in the ecosystem.

Brian, 2026-12-14 23:37 CST: "i need meghan's telegram and heartbeats
to be wired into atlas, my actual calendar... etc"

Before this wire (verified 2026-12-14): Meghan's Telegram exchanges
lived only in the OpenClaw session store on alpha
(~/.openclaw/agents/main/sessions). Her coded heartbeat write-back to
altair.second_brain works, but nothing carried Telegram decisions into
second_brain / captures / Atlas. This tool is that carry, in code:

  CODE does, every run, no model:
    1. Find Meghan's Telegram direct session(s) from sessions.json
       (agent:main:telegram:*:direct:* keys only — groups excluded).
    2. Parse user/assistant text messages. Skip empty messages, cron
       injections ([cron:...]), and heartbeat polls — machinery noise
       is not a decision.
    3. Each Brian->Meghan exchange (assistant reply + preceding Brian
       message) is hashed; unseen exchanges land in
       altair.second_brain (source='meghan-telegram', dedupe hash in
       content) AND as an Intel Bridge capture at team_working depth
       (never brian_decision: Brian already said it; system_self never
       reaches his calendar, and neither does an echo of his own chat).
    4. Pulse Lyra's common table (clerk_checkins) with counts so a
       silent wire is visible as absence.
    5. State table successbrian_os.meghan_wire_state records processed
       hashes; re-runs are free and idempotent.

Historical backfill is NOT automatic: older Telegram sessions are not
reliably mapped in sessions.json, and bulk-importing chat history is a
Brian ruling. This wire carries from first run forward.

CLI:
  meghan_telegram_wire.py run [--dry-run]
  meghan_telegram_wire.py selftest
"""
import argparse
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402
import meghan_question_push as mqp  # noqa: E402

SESSIONS_DIR = os.path.expanduser("~/.openclaw/agents/main/sessions")
SKIP_PREFIXES = ("[cron:", "HEARTBEAT", "[heartbeat")
MAX_CHARS = 6000

STATE_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.meghan_wire_state (
    exchange_hash text PRIMARY KEY,
    session_id text NOT NULL,
    second_brain_id bigint,
    capture_id bigint,
    processed_at timestamptz NOT NULL DEFAULT now()
)"""


def _text(content):
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = [p.get("text", "") for p in content
                 if isinstance(p, dict) and p.get("type") == "text"]
        return "\n".join(p for p in parts if p).strip()
    return ""


def parse_exchanges(path, session_id):
    """Yield {hash, session_id, ts, brian, meghan} per exchange."""
    pending_user = None
    out = []
    with open(path, errors="ignore") as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            m = o.get("message") or {}
            if not isinstance(m, dict):
                continue
            role = m.get("role")
            if role not in ("user", "assistant"):
                continue
            txt = _text(m.get("content"))
            if not txt or txt.startswith(SKIP_PREFIXES):
                if role == "user":
                    pending_user = None
                continue
            if role == "user":
                pending_user = (o.get("timestamp"), txt)
            else:
                brian_ts, brian_txt = pending_user or (None, "")
                ts = o.get("timestamp")
                h = hashlib.sha256(
                    f"{session_id}|{ts}|{brian_txt}|{txt}".encode()
                ).hexdigest()[:32]
                out.append({"hash": h, "session_id": session_id,
                            "ts": ts, "brian": brian_txt, "meghan": txt})
                pending_user = None
    return out


def telegram_direct_sessions(sessions_dir=SESSIONS_DIR):
    idx = os.path.join(sessions_dir, "sessions.json")
    with open(idx) as f:
        sessions = json.load(f)
    found = []
    for key, v in sessions.items():
        if ":telegram:" in key and ":direct:" in key and isinstance(v, dict):
            sid = v.get("sessionId")
            path = os.path.join(sessions_dir, f"{sid}.jsonl")
            if sid and os.path.exists(path):
                found.append((key, sid, path))
    return found


def run(dry_run=False, sessions_dir=SESSIONS_DIR):
    sbos_common.pg_exec(STATE_DDL)
    seen = {r[0] for r in sbos_common.pg_rows(
        "SELECT exchange_hash FROM successbrian_os.meghan_wire_state")}
    landed, skipped_seen, exchanges = [], 0, 0
    for _key, sid, path in telegram_direct_sessions(sessions_dir):
        for ex in parse_exchanges(path, sid):
            exchanges += 1
            if ex["hash"] in seen:
                skipped_seen += 1
                continue
            if dry_run:
                landed.append({"hash": ex["hash"], "dry_run": True})
                continue
            content = (f"Brian (Telegram): {ex['brian'][:MAX_CHARS]}\n\n"
                       f"Meghan (Telegram): {ex['meghan'][:MAX_CHARS]}\n\n"
                       f"[meghan-telegram-wire hash={ex['hash']} "
                       f"session={sid} ts={ex['ts']}]")
            sb_id = sbos_common.pg_one(
                """INSERT INTO altair.second_brain
                     (topic, category, content, confidence, source,
                      verification, expires_at, tags)
                   VALUES (%s,'decision',%s,'high','meghan-telegram',
                           'meghan_telegram_wire.py, session-store read',
                           now() + interval '365 days',
                           ARRAY['meghan','telegram','wire'])
                   RETURNING id""",
                (f"Meghan Telegram exchange {str(ex['ts'])[:10]}", content))
            cap_id = sbos_common.pg_one(
                """INSERT INTO atlas.scattered_captures
                     (title, raw_text, context, status, depth)
                   VALUES (%s,%s,%s,'triaged','team_working')
                   RETURNING id""",
                (f"Meghan Telegram decision {str(ex['ts'])[:10]}",
                 content[:MAX_CHARS],
                 f"second_brain id={sb_id}; wire hash={ex['hash']}"))
            sbos_common.pg_exec(
                """INSERT INTO successbrian_os.meghan_wire_state
                     (exchange_hash, session_id, second_brain_id, capture_id)
                   VALUES (%s,%s,%s,%s)
                   ON CONFLICT (exchange_hash) DO NOTHING""",
                (ex["hash"], sid, sb_id, cap_id))
            landed.append({"hash": ex["hash"], "second_brain_id": sb_id,
                           "capture_id": cap_id})
            # Brian 2026-12-16: a reply to a pushed Meghan question
            # marks it answered and writes back (hash match, else the
            # one sent unanswered question).
            try:
                qa = mqp.capture_from_wire(ex["brian"], ex["meghan"],
                                           ex.get("ts"))
                if qa.get("answered"):
                    landed[-1]["question_answer"] = qa
            except Exception as e:
                landed[-1]["question_answer_error"] = str(e)[:300]
    result = {"exchanges_seen": exchanges, "already_wired": skipped_seen,
              "landed": landed, "dry_run": dry_run}
    if not dry_run:
        try:
            sbos_common.pulse(
                "meghan-telegram-wire",
                f"hi lyra, meghan telegram wire: {len(landed)} exchange(s) "
                f"landed in second_brain+captures, {skipped_seen} already wired",
                {"kind": "meghan_telegram_wire", "landed": len(landed),
                 "already_wired": skipped_seen, "exchanges": exchanges})
        except Exception:
            pass
    return result


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        sid = "test-session-0001"
        rows = [
            {"timestamp": "2026-12-14T00:00:00Z", "message": {
                "role": "user", "content": "[cron:x] do chores"}},
            {"timestamp": "2026-12-14T00:01:00Z", "message": {
                "role": "assistant", "content": ""}},
            {"timestamp": "2026-12-14T00:02:00Z", "message": {
                "role": "user", "content": "Meghan, rule on the widget price"}},
            {"timestamp": "2026-12-14T00:03:00Z", "message": {
                "role": "assistant", "content": [
                    {"type": "text", "text": "Decision: hold price, owner altair"}]}},
        ]
        with open(os.path.join(d, f"{sid}.jsonl"), "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        with open(os.path.join(d, "sessions.json"), "w") as f:
            json.dump({"agent:main:telegram:default:direct:1":
                       {"sessionId": sid},
                       "agent:main:telegram:group:@brian":
                       {"sessionId": "group-skip"}}, f)
        found = telegram_direct_sessions(d)
        assert len(found) == 1 and found[0][1] == sid, found
        ex = parse_exchanges(found[0][2], sid)
        assert len(ex) == 1, ex
        assert ex[0]["brian"].startswith("Meghan, rule"), ex
        assert "hold price" in ex[0]["meghan"], ex
        assert len(ex[0]["hash"]) == 32
    print("SELFTEST PASS meghan_telegram_wire: direct-only, cron/empty "
          "skipped, exchange pairing + hash ok")
    return True


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--dry-run", action="store_true")
    sub.add_parser("selftest")
    a = p.parse_args(argv)
    if a.cmd == "run":
        print(json.dumps(run(dry_run=a.dry_run), default=str))
    else:
        selftest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
