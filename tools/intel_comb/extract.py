#!/usr/bin/env python3
"""Intel combing extractor: chunks -> structured intel items.

Sends pending intel_comb_chunks to node-zero's local Qwen3 8B
(Ollama, localhost-only there; reached through an SSH tunnel from
alpha) with a tight script-shaped prompt. Output items land in
intel_comb_items as judge_status='proposal' — NOT fact until the
Sonic judge gate passes them. Resumable: state per chunk in
Postgres; safe to stop and restart. Concurrency 1 by design so
node-zero's website/enrichment are not starved; backs off on error.

Usage: extract.py [--limit N] [--source SRC]
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intel_comb_common import (connect, init_tables,  # noqa: E402
                               lookup_or_propose_entity, redact)

MODEL = "qwen3:8b-q4_K_M"
TUNNEL_PORT = 18134
NODE_ZERO = "root@100.118.196.66"

PROMPT = """/no_think
You extract intel from conversation transcripts for a personal
ecosystem database. Read the transcript chunk and return ONLY a
JSON object, no prose, in exactly this shape:
{"items": [{"kind": "decision|fact|person|project|money|open_loop",
             "text": "one plain sentence, specific, with names/numbers/dates as stated",
             "confidence": 0.0,
             "entities": [{"name": "canonical name",
                           "kind": "person|company|product|project|place|other",
                           "aliases": ["other names used for it in the text"]}],
             "quote": "short exact quote from the transcript supporting this item"}]}
Rules:
- Extract only things actually stated: decisions or rulings made,
  durable facts, people and their roles/relationships, projects
  and their state, money amounts/commitments, open loops or
  unfinished work.
- Skip greetings, status chatter, tool output, repeated automated
  prompts, and anything you are unsure was really said.
- Never include passwords, keys, tokens, or credential values.
  If a credential is mentioned, say only that it exists.
- Confidence: 0.9 stated plainly, 0.6 implied, below 0.5 skip it.
- If nothing qualifies, return {"items": []}.
- At most 25 items. Merge duplicates.
- Name every entity the item is about; aliases only as written in the text.

Transcript chunk:
---
%s
---"""


def ensure_tunnel():
    """SSH tunnel alpha -> node-zero Ollama (localhost-only there)."""
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{TUNNEL_PORT}/api/tags", timeout=5)
        return None
    except Exception:
        pass
    proc = subprocess.Popen(
        ["ssh", "-N", "-o", "ConnectTimeout=15", "-o", "ExitOnForwardFailure=yes",
         "-L", f"{TUNNEL_PORT}:127.0.0.1:11434", NODE_ZERO],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        time.sleep(1)
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{TUNNEL_PORT}/api/tags", timeout=5)
            return proc
        except Exception:
            if proc.poll() is not None:
                raise RuntimeError("ssh tunnel to node-zero failed")
    raise RuntimeError("ssh tunnel to node-zero timed out")


def extract_chunk(text):
    payload = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": PROMPT % text}],
        "stream": False,
        "format": "json",
        "think": False,
        "options": {"temperature": 0, "num_ctx": 16384, "num_predict": 900},
    }).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{TUNNEL_PORT}/api/chat", data=payload,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        resp = json.loads(r.read())
    content = resp["message"]["content"]
    parsed = json.loads(content)
    items = parsed.get("items", []) if isinstance(parsed, dict) else []
    clean = []
    for it in items:
        if not isinstance(it, dict):
            continue
        kind = str(it.get("kind", "fact")).lower()
        if kind not in ("decision", "fact", "person", "project", "money", "open_loop"):
            kind = "fact"
        txt, _ = redact(str(it.get("text", "")).strip())
        if len(txt) < 15:
            continue
        try:
            conf = float(it.get("confidence", 0.6))
        except Exception:
            conf = 0.6
        ents = []
        for e in it.get("entities") or []:
            if isinstance(e, dict) and str(e.get("name", "")).strip():
                ents.append({"name": str(e["name"]).strip(),
                             "kind": str(e.get("kind", "other")),
                             "aliases": [str(a) for a in (e.get("aliases") or [])]})
        quote, _ = redact(str(it.get("quote", "")).strip()[:300])
        clean.append({"kind": kind, "text": txt,
                      "confidence": max(0.0, min(1.0, conf)),
                      "entities": ents, "quote": quote})
    return clean, resp.get("eval_count"), resp.get("total_duration")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--source", default=None)
    args = ap.parse_args()
    tunnel = ensure_tunnel()
    conn = connect()
    init_tables(conn)
    done = failed = 0
    started = time.time()
    try:
        while True:
            if args.limit and done + failed >= args.limit:
                break
            with conn.cursor() as cur:
                q = ("SELECT chunk_id, source, chunk_date, provenance, text "
                     "FROM successbrian_os.intel_comb_chunks "
                     "WHERE status='pending' AND attempts < 3 ")
                params = []
                if args.source:
                    q += "AND source=%s "
                    params.append(args.source)
                q += "ORDER BY chunk_date NULLS LAST, chunk_id LIMIT 1"
                cur.execute(q, params)
                row = cur.fetchone()
            if not row:
                print("no pending chunks", flush=True)
                break
            cid, source, cdate, prov, text = row
            t0 = time.time()
            try:
                items, eval_count, _ = extract_chunk(text)
            except Exception as e:
                failed += 1
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE successbrian_os.intel_comb_chunks SET attempts=attempts+1, "
                        "last_error=%s, status=CASE WHEN attempts+1>=3 THEN 'failed' ELSE 'pending' END, "
                        "updated_at=now() WHERE chunk_id=%s", (str(e)[:300], cid))
                conn.commit()
                print(f"FAIL {cid} {str(e)[:120]}", flush=True)
                time.sleep(30)  # back off; node-zero also serves site/enrichment
                continue
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE successbrian_os.intel_comb_chunks SET status='done', model=%s, "
                    "extracted=%s, updated_at=now() WHERE chunk_id=%s",
                    (MODEL, json.dumps({"items": items}), cid))
                for it in items:
                    span_start = text.find(it["quote"]) if it["quote"] else -1
                    dedupe = hashlib.sha256(
                        (it["kind"] + "\0" + it["text"].lower()).encode()).hexdigest()
                    cur.execute(
                        "INSERT INTO successbrian_os.intel_comb_items "
                        "(chunk_id, source, kind, item_text, confidence, provenance, "
                        "entities, span_start, span_end, span_quote, observed_date, "
                        "dedupe_hash) VALUES (%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s) "
                        "RETURNING id",
                        (cid, source, it["kind"], it["text"], it["confidence"],
                         f"{prov}; chunk date {cdate}", json.dumps(it["entities"]),
                         span_start if span_start >= 0 else None,
                         span_start + len(it["quote"]) if span_start >= 0 else None,
                         it["quote"] or None, cdate, dedupe))
                    item_id = cur.fetchone()[0]
                    workspace = None
                    for e in it["entities"]:
                        card = lookup_or_propose_entity(
                            cur, e["name"], e.get("kind"), e.get("aliases"))
                        if card:
                            cur.execute(
                                "INSERT INTO successbrian_os.intel_comb_fact_entities "
                                "(item_id, entity_id) VALUES (%s,%s) "
                                "ON CONFLICT DO NOTHING", (item_id, card[0]))
                            workspace = workspace or card[2]
                    if workspace:
                        cur.execute(
                            "UPDATE successbrian_os.intel_comb_items "
                            "SET allm_workspace=%s, allm_pointer=%s WHERE id=%s",
                            (workspace, f"intel-comb-{source}-batch", item_id))
            conn.commit()
            done += 1
            print(f"done {cid} items={len(items)} secs={time.time()-t0:.0f} "
                  f"total_done={done} elapsed_min={(time.time()-started)/60:.1f}", flush=True)
    finally:
        conn.close()
        if tunnel:
            tunnel.terminate()
    print(f"run complete: done={done} failed={failed}")


if __name__ == "__main__":
    main()
