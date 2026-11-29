"""Split-packet tests (Brian 2026-10-31): the clerk's groundwork
questions are NOT on the first-read page and ARE delivered at the
answer/decide stage. Run: python3 board/test_packet_split.py"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from board.harness.agenda import (  # noqa: E402
    AgendaItem, EASY_BLOCK_HEADER, JsonlAgenda, _parse_atlas_rows,
    split_easy_block)
from board import scatter_clerk  # noqa: E402

EASY = list(scatter_clerk.EASY_QUESTIONS)

PACKET = "\n".join(
    ["WHAT THIS IS: a test packet",
     "",
     "SCATTER PACKET — test thing",
     "",
     "WHY IT MATTERS:",
     "- (capture #1) it matters because reasons",
     "",
     "THE DILEMMA: promote, park, or discard?",
     "",
     EASY_BLOCK_HEADER]
    + [f"{i}. {q}" for i, q in enumerate(EASY, 1)]
    + ["",
       "BLOG CONTEXT (attached by the clerk):",
       "- some blog line",
       "",
       "SOURCE: atlas.scattered_captures #1"])

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


# 1. the split itself
page, parsed = split_easy_block(PACKET)
check("block removed from page", EASY_BLOCK_HEADER not in page)
check("no groundwork question left on page",
      all(q not in page for q in EASY))
check("page keeps why/dilemma/blog/source",
      all(s in page for s in ("WHY IT MATTERS:", "THE DILEMMA:",
                              "BLOG CONTEXT", "SOURCE:")))
check("parsed questions == the seven", parsed == EASY)

# 2. no block -> unchanged
plain = "Just a title and some facts.\nNo block here."
p2, q2 = split_easy_block(plain)
check("no-block text unchanged", p2 == plain and q2 == [])

# 3. header without numbered questions -> unchanged
hdr = "Facts.\n\nQUESTIONS FOR THE JUDGES:\n(none listed)"
p3, q3 = split_easy_block(hdr)
check("bare header left alone", p3 == hdr and q3 == [])

# 4. AgendaItem delivery by stage
item = AgendaItem(key="task:x", kind="task", title="x", text=page,
                  easy_questions=EASY)
check("first-read page has no groundwork",
      EASY_BLOCK_HEADER not in item.text)
decide = item.decide_text()
check("decide text carries the groundwork",
      EASY_BLOCK_HEADER in decide and all(q in decide for q in EASY))
bare = AgendaItem(key="task:y", kind="task", title="y", text=plain)
check("no groundwork -> decide text is the page",
      bare.decide_text() == plain)

# 5. Atlas row with stored easy_questions
details = {"question": PACKET, "easy_questions": EASY, "theme": "scatter"}
row = "\t".join(["task:ssb-packet-1", "atlas_task", "Scatter packet: t",
                 "queued", json.dumps(details)])
items = _parse_atlas_rows(row)
check("atlas row parsed", len(items) == 1)
if items:
    it = items[0]
    check("atlas item page is clean", EASY_BLOCK_HEADER not in it.text)
    check("atlas item groundwork kept separate",
          it.easy_questions == EASY)

# 6. legacy Atlas row (groundwork only inside the text)
details2 = {"question": PACKET, "theme": "scatter"}
row2 = "\t".join(["task:ssb-packet-2", "atlas_task", "Scatter packet: t",
                  "queued", json.dumps(details2)])
items2 = _parse_atlas_rows(row2)
check("legacy row parsed", len(items2) == 1)
if items2:
    it2 = items2[0]
    check("legacy page is clean", EASY_BLOCK_HEADER not in it2.text)
    check("legacy groundwork recovered from the text",
          it2.easy_questions == EASY)
    check("legacy decide text restores the block",
          EASY_BLOCK_HEADER in it2.decide_text())

# 7. jsonl agenda rows split too
with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
    f.write(json.dumps({"key": "task:j1", "kind": "task", "title": "j",
                        "text": PACKET}) + "\n")
    jpath = f.name
jitems = JsonlAgenda(jpath).fetch()
check("jsonl item page is clean",
      len(jitems) == 1 and EASY_BLOCK_HEADER not in jitems[0].text
      and jitems[0].easy_questions == EASY)
os.unlink(jpath)

# 8. the clerk no longer prints the groundwork on new packets
scatter_clerk._model_head = lambda members: None
members = [{"id": 1, "title": "A test widget idea",
            "context": "Brian noted a test widget idea.",
            "raw": "", "recommendation": None, "score": None}]
out = scatter_clerk.packet_text(members)
check("new clerk packet has no groundwork block",
      EASY_BLOCK_HEADER not in out and all(q not in out for q in EASY))
check("new clerk packet keeps why/dilemma/source",
      "WHY IT MATTERS:" in out and "THE DILEMMA:" in out
      and "SOURCE: atlas.scattered_captures #1" in out)

print("ALL PASS" if not fails else f"{len(fails)} FAILURES: {fails}")
sys.exit(1 if fails else 0)
