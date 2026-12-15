#!/usr/bin/env python3
"""Strip Mavity OpenClaw session transcripts to conversation text
and load source-agnostic chunks into intel_comb_chunks.

Code only, no model: keep user+assistant text, drop toolResult /
thinking / custom noise, dedupe exact repeated messages (checkpoint
files and automated prompts repeat a lot), redact credential-looking
values, chunk to ~24k chars with session/date provenance headers.

Usage: strip_mavity.py <sessions_dir> [--dry-run]
"""
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intel_comb_common import chunk_id, connect, init_tables, redact  # noqa: E402

SOURCE = "mavity-openclaw"
CHUNK_CHARS = 24000


def session_messages(path):
    """Yield (role, text, timestamp) for user/assistant text only."""
    with open(path, errors="ignore") as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            m = o.get("message") or {}
            if not isinstance(m, dict) or m.get("role") not in ("user", "assistant"):
                continue
            c = m.get("content")
            parts = []
            if isinstance(c, str):
                parts.append(c)
            elif isinstance(c, list):
                for p in c:
                    if isinstance(p, dict) and p.get("type") == "text":
                        parts.append(p.get("text", ""))
            text = "\n".join(p for p in parts if p and p.strip())
            if text.strip():
                yield m["role"], text.strip(), o.get("timestamp", "")


def main():
    sessions_dir = sys.argv[1]
    dry = "--dry-run" in sys.argv
    files = []
    for e in os.scandir(sessions_dir):
        n = e.name
        if n.endswith(".jsonl") and not n.endswith(".trajectory.jsonl"):
            files.append(e)
    files.sort(key=lambda e: e.stat().st_mtime)
    print(f"session files: {len(files)}", flush=True)

    seen = set()          # exact-message dedupe (role+text hash)
    stats = collections.Counter()
    chunks = []           # (chunk_id, source_id, date, provenance, text)
    buf, buf_meta = [], None

    def flush():
        nonlocal buf, buf_meta
        if not buf:
            return
        text = "\n\n".join(buf)
        sid, date, prov = buf_meta
        seq = sum(1 for c in chunks if c[1] == sid)
        chunks.append((chunk_id(SOURCE, sid, seq, text), sid, date, prov, text))
        buf, buf_meta = [], None

    for e in files:
        sid = e.name[:-len(".jsonl")]
        msgs = list(session_messages(e.path))
        if not msgs:
            stats["empty_sessions"] += 1
            continue
        date = (msgs[0][2] or "")[:10] or None
        kept = []
        for role, text, ts in msgs:
            stats["messages"] += 1
            stats["raw_chars"] += len(text)
            h = hashlib.sha256((role + "\0" + text).encode()).hexdigest()
            if len(text) > 120 and h in seen:
                stats["deduped_messages"] += 1
                stats["deduped_chars"] += len(text)
                continue
            seen.add(h)
            text, nred = redact(text)
            stats["redactions"] += nred
            kept.append(f"[{role}] {text}")
            stats["kept_chars"] += len(text)
        if not kept:
            stats["fully_deduped_sessions"] += 1
            continue
        header = f"--- session {sid} date {date or 'unknown'} source {SOURCE} ---"
        block = header + "\n" + "\n\n".join(kept)
        if buf and sum(len(b) for b in buf) + len(block) > CHUNK_CHARS:
            flush()
        if len(block) > CHUNK_CHARS:  # one huge session: split it
            flush()
            for i in range(0, len(block), CHUNK_CHARS):
                piece = block[i:i + CHUNK_CHARS]
                seq = sum(1 for c in chunks if c[1] == sid)
                chunks.append((chunk_id(SOURCE, sid, seq, piece), sid, date,
                               f"mavity session {sid}", piece))
            continue
        if buf_meta is None:
            buf_meta = (sid, date, f"mavity sessions from {sid}")
        buf.append(block)
    flush()

    total_chars = sum(len(c[4]) for c in chunks)
    print(f"stats: {dict(stats)}")
    print(f"chunks: {len(chunks)}  stripped MB: {total_chars/1e6:.1f}")
    if dry:
        print("dry run, nothing written")
        return
    conn = connect()
    init_tables(conn)
    with conn.cursor() as cur:
        for cid, sid, date, prov, text in chunks:
            cur.execute(
                "INSERT INTO successbrian_os.intel_comb_chunks "
                "(chunk_id, source, source_id, chunk_date, provenance, chars, text) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (chunk_id) DO NOTHING",
                (cid, SOURCE, sid, date, prov, len(text), text))
    conn.commit()
    with conn.cursor() as cur:
        cur.execute("SELECT status, count(*) FROM successbrian_os.intel_comb_chunks "
                    "WHERE source=%s GROUP BY status", (SOURCE,))
        print("chunk rows by status:", cur.fetchall())
    conn.close()


if __name__ == "__main__":
    main()
