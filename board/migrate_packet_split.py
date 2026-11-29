"""One-time split of already-queued packets (Brian 2026-10-31).

For every atlas_task node whose stored packet text still prints the
QUESTIONS FOR THE JUDGES block: remove the block from details.question
and make sure the questions live in details.easy_questions (parsed from
the block when the field is missing). The harness already delivers the
split at load time (agenda.split_easy_block); this makes the STORED
packet match. Dry-run by default; --apply writes, after backing the
original rows up to ~/backups/packet-split-20261031/.

Run from ~/successbrian-os:  python3 board/migrate_packet_split.py [--apply]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import psycopg2  # noqa: E402

from board.harness.agenda import split_easy_block  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
args = ap.parse_args()

conn = psycopg2.connect(dbname="ecosystem_central", user="successbrian",
                        host="localhost")
cur = conn.cursor()
cur.execute(
    "SELECT node_key, details FROM atlas.nodes "
    "WHERE node_type = 'atlas_task' "
    "AND details->>'question' LIKE '%QUESTIONS FOR THE JUDGES:%' "
    "ORDER BY node_key")
rows = cur.fetchall()
print(f"packets carrying the printed block: {len(rows)}")

updates, skipped, backup = [], [], []
for key, details in rows:
    details = details or {}
    page, parsed = split_easy_block(details.get("question") or "")
    if not parsed:
        skipped.append(key)
        continue
    new_details = dict(details)
    new_details["question"] = page
    if not new_details.get("easy_questions"):
        new_details["easy_questions"] = parsed
    updates.append((key, new_details))
    backup.append({"node_key": key, "details": details})

print(f"would split: {len(updates)}; skipped (no numbered block): "
      f"{len(skipped)} {skipped[:5]}")
if updates:
    k, d = updates[0]
    print(f"sample {k}: groundwork questions preserved: "
          f"{len(d.get('easy_questions') or [])}; block in new text: "
          f"{'QUESTIONS FOR THE JUDGES' in d['question']}")

if not args.apply:
    print("DRY RUN — nothing written. Re-run with --apply to write.")
    sys.exit(0)

bdir = os.path.expanduser("~/backups/packet-split-20261031")
os.makedirs(bdir, exist_ok=True)
bpath = os.path.join(bdir, "atlas-packets-before-split.json")
with open(bpath, "w") as f:
    json.dump(backup, f, indent=1)
print(f"backup of {len(backup)} original packets: {bpath}")

for key, new_details in updates:
    cur.execute("UPDATE atlas.nodes SET details = %s::jsonb "
                "WHERE node_key = %s", (json.dumps(new_details), key))
conn.commit()
cur.execute(
    "SELECT count(*) FROM atlas.nodes WHERE node_type = 'atlas_task' "
    "AND details->>'question' LIKE '%QUESTIONS FOR THE JUDGES:%'")
print(f"VERIFY: packets still carrying the printed block: {cur.fetchone()[0]}")
cur.execute(
    "SELECT count(*) FROM atlas.nodes WHERE node_type = 'atlas_task' "
    "AND jsonb_array_length(coalesce(details->'easy_questions', '[]'::jsonb)) = 7")
print(f"VERIFY: packets with the 7 groundwork questions stored separately: "
      f"{cur.fetchone()[0]}")
conn.close()
print("MIGRATION DONE")
