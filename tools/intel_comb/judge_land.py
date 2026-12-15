#!/usr/bin/env python3
"""Intel combing judge gate + landing.

Extracted items are proposals. Nothing lands as fact until judged:
the standing gate is Sonic (judge tier); Spencer may judge a proof
batch, labeled as such. Keepers land two ways (Brian 2026-12-13:
intel pieces into database rows, long content into AnythingLLM):
  1. altair.second_brain via tools/second_brain.py, long expiry,
     provenance in source/tags.
  2. A distilled intel document per source+batch into the
     AnythingLLM 'intel-comb' workspace via allm_embed.

Usage:
  judge_land.py list [--limit N]          show proposals
  judge_land.py keep <id> [<id>...] --judge sonic|spencer-proof
  judge_land.py reject <id> [<id>...] --note "..."
  judge_land.py land [--limit N]          land keepers not yet landed
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools/atlas"))
from intel_comb_common import connect, init_tables  # noqa: E402

WORKSPACE = "intel-comb"


def ensure_workspace():
    import allm_embed
    key = allm_embed._key()
    try:
        allm_embed._post("/api/v1/workspace/new",
                         {"name": "Intel Comb", "slug": WORKSPACE}, key)
        print(f"created AnythingLLM workspace {WORKSPACE}")
    except Exception as e:
        print(f"workspace create note (may already exist): {str(e)[:120]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "keep", "reject", "land"])
    ap.add_argument("ids", nargs="*", type=int)
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--judge", default="spencer-proof")
    ap.add_argument("--note", default="")
    args = ap.parse_args()
    conn = connect()
    init_tables(conn)
    cur = conn.cursor()
    if args.cmd == "list":
        cur.execute("SELECT id, kind, confidence, left(item_text,160), provenance "
                    "FROM successbrian_os.intel_comb_items WHERE judge_status='proposal' "
                    "ORDER BY confidence DESC LIMIT %s", (args.limit,))
        for r in cur.fetchall():
            print(r)
    elif args.cmd in ("keep", "reject"):
        status = "keeper" if args.cmd == "keep" else "rejected"
        note = f"judged by {args.judge}" + (f": {args.note}" if args.note else "")
        cur.execute("UPDATE successbrian_os.intel_comb_items SET judge_status=%s, "
                    "judge_note=%s WHERE id = ANY(%s)", (status, note, args.ids))
        print(f"{status}: {cur.rowcount} items")
        conn.commit()
    elif args.cmd == "land":
        cur.execute("SELECT id, source, kind, item_text, confidence, provenance, judge_note "
                    "FROM successbrian_os.intel_comb_items "
                    "WHERE judge_status='keeper' AND second_brain_id IS NULL "
                    "ORDER BY id LIMIT %s", (args.limit,))
        rows = cur.fetchall()
        print(f"landing {len(rows)} keepers")
        landed = []
        for iid, source, kind, text, conf, prov, note in rows:
            content = (f"Intel comb ({source}, {kind}, confidence {conf}): {text}\n"
                       f"Provenance: {prov}. {note}. Extracted by node-zero Qwen3 8B "
                       f"from archived transcripts; judged before landing.")
            out = subprocess.run(
                [sys.executable, os.path.expanduser("~/successbrian-os/tools/second_brain.py"),
                 "--topic", f"intel-comb {source} {kind}: {text[:80]}",
                 "--content", content, "--category", "intel-comb",
                 "--confidence", "high" if (conf or 0) >= 0.85 else "medium",
                 "--source", f"intel-comb:{source}",
                 "--verification", note or "judged keeper",
                 "--expires-days", "3650",
                 "--tags", f"intel-comb,{source},{kind}"],
                capture_output=True, text=True)
            print(iid, out.stdout.strip()[-200:], out.stderr.strip()[-200:])
            if out.returncode != 0:
                continue
            landed.append((iid, source, kind, text, prov))
            # second_brain.py prints no id; read it back by topic
            topic = f"intel-comb {source} {kind}: {text[:80]}"
            cur.execute("SELECT id FROM altair.second_brain WHERE topic=%s "
                        "ORDER BY id DESC LIMIT 1", (topic,))
            sb = cur.fetchone()
            cur.execute("UPDATE successbrian_os.intel_comb_items SET second_brain_id=%s "
                        "WHERE id=%s", (sb[0] if sb else -1, iid))
            conn.commit()
        if landed:
            ensure_workspace()
            import allm_embed
            by_source = {}
            for iid, source, kind, text, prov in landed:
                by_source.setdefault(source, []).append(f"- [{kind}] {text} ({prov})")
            for source, lines in by_source.items():
                doc = (f"# Intel comb distilled intel — {source}\n\n"
                       f"Judged keepers extracted from {source} by node-zero Qwen3 8B, "
                       f"landed after judging. Raw archive and chunk provenance live in "
                       f"successbrian_os.intel_comb_chunks / intel_comb_items.\n\n"
                       + "\n".join(lines) + "\n")
                name = f"intel-comb-{source}-batch-{landed[0][0]}-{landed[-1][0]}.md"
                allm_embed.embed_latest(WORKSPACE, name, doc)
                print(f"AnythingLLM {WORKSPACE}: {name} ({len(lines)} items)")
    conn.close()


if __name__ == "__main__":
    main()
