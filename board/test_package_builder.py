"""Package-builder tests (Brian 2026-10-31): the clerk's three-engine
package writer files a real page + decide-stage questions, preserves
the item's record fields, and is idempotent. Engines are stubbed.
Run: python3 board/test_package_builder.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from board import package_builder as pb  # noqa: E402

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


class FakeConn:
    def commit(self):
        pass

    def rollback(self):
        pass


class FakeCur:
    def __init__(self):
        self.updates = []

    def execute(self, sql, params=None):
        if "brian_decisions" in sql:
            raise Exception("no decisions table in test")
        if sql.strip().upper().startswith("UPDATE"):
            self.updates.append((sql, params))

    def fetchall(self):
        return []

    def fetchone(self):
        return None


DRAFT = """WHAT THIS IS:
A test gate about a machine.

WHY IT MATTERS:
It blocks the factory.

WHAT BLOCKS IT OR WHAT IS BEING DECIDED:
It clears when Brian says the purchase is done.

FACTS ON RECORD:
- Drew Covi machine $550
- Status pending

WHAT IS NOT KNOWN:
Whether Brian will buy it.

EXTRA QUESTIONS:
1. Has the listing been re-checked this week?
2. What budget line pays for the machine?
3. Who picks it up if bought?"""

pb.conn = FakeConn()
pb.research = lambda cur, node: "RESEARCH STUB: second brain mentions the machine."
pb.penny_extract = lambda source: ["- Drew Covi machine $550",
                                   "- Status pending"]
pb.morpheus_draft = lambda name, facts, source: DRAFT
pb.sonic_verify = lambda page, source: (
    page + "\n\nDECIDED BEFORE / STANDING RULES:\n"
    "Nothing in the record shows a prior decision.")
pb.board_questions_for = lambda key: ["When was the listing last checked?"]
pb.resolve_questions = lambda qs, source: [
    {"question": qs[0], "answer": "Checked Oct 26 at $550."}]

node = {"node_key": "gate:test", "node_type": "gate",
        "name": "Test Gate (Thing)", "status": "pending",
        "details": {"note": "Clears when Brian says so.",
                    "candidate": "Drew Covi machine $550"}}
cur = FakeCur()
key, status, built = pb.build_package(cur, node)
check("build reports built", status.startswith("built"))
page, easy, engines, resolved = built
check("all three engines worked",
      engines == ["penny", "morpheus", "sonic"])
check("page has the package sections",
      "WHAT THIS IS:" in page and "FACTS ON RECORD:" in page
      and "DECIDED BEFORE / STANDING RULES:" in page)
check("extra questions split off the page",
      "EXTRA QUESTIONS:" not in page)
check("decide questions = standing seven + packet-specific",
      len(easy) == len(pb.EASY_QUESTIONS) + 3
      and easy[:len(pb.EASY_QUESTIONS)] == list(pb.EASY_QUESTIONS)
      and "Has the listing been re-checked this week?" in easy)
check("clerk resolved the in-house question",
      len(resolved) == 1
      and resolved[0]["answer"] == "Checked Oct 26 at $550.")
check("page carries the answered-from-the-record section",
      "ANSWERED FROM THE RECORD" in page)
check("one UPDATE filed", len(cur.updates) == 1)
if cur.updates:
    filed = json.loads(cur.updates[0][1][0])
    check("filed page is the verified page", filed["question"] == page)
    check("record fields preserved",
      filed["note"] == "Clears when Brian says so."
      and filed["candidate"] == "Drew Covi machine $550")
    check("package stamp written",
      filed["package"]["engines"] == ["penny", "morpheus", "sonic"])
    check("resolved answers filed into the record",
      filed["clerk_resolved"][0]["question"]
      == "When was the listing last checked?"
      and filed["package"]["resolved"] == 1)
    # idempotency: same source -> no rebuild
    node2 = dict(node)
    node2["details"] = filed
    cur2 = FakeCur()
    _, status2, built2 = pb.build_package(cur2, node2)
    check("unchanged source is not rebuilt",
          status2.startswith("current") and built2 is None
          and not cur2.updates)

# research subjects come off the label, bookkeeping stripped
# an unverified package never counts as current: it rebuilds
_orig_verify = pb.sonic_verify
pb.sonic_verify = lambda page, source: (_ for _ in ()).throw(
    RuntimeError("sonic busy"))
node4 = {"node_key": "gate:test-unverified", "node_type": "gate",
         "name": "Unverified Gate", "status": "pending",
         "details": {"note": "x"}}
cur4 = FakeCur()
_, _, built4 = pb.build_package(cur4, node4)
filed4 = json.loads(cur4.updates[0][1][0])
check("unverified package is stamped verified=False",
      filed4["package"]["verified"] is False)
node4b = dict(node4)
node4b["details"] = filed4
cur4b = FakeCur()
_, status4b, _ = pb.build_package(cur4b, node4b)
check("unverified package rebuilds instead of skipping",
      not status4b.startswith("current"))
pb.sonic_verify = _orig_verify

# improvement watch: desk items get a fitness check, others do not
check("fitness subject detected for a desk item",
      pb.fitness_subject({"name": "DealsDesk purchase advice",
                          "node_key": "task:dealsdesk-advice"})
      == "dealsdesk")
check("no fitness subject for a plain gate",
      pb.fitness_subject({"name": "Test Gate (Thing)",
                          "node_key": "gate:test"}) is None)
pb.fit_check = lambda subject, source: (
    "CURRENT BUILD:\nstub build\n\nCAN IT DO BETTER:\nstub better")
_orig_board_qs = pb.board_questions_for
pb.board_questions_for = lambda key: []
node3 = {"node_key": "task:dealsdesk-advice", "node_type": "task",
         "name": "DealsDesk purchase advice", "status": "open",
         "details": {"note": "DealsDesk should advise what and when."}}
cur3 = FakeCur()
_, _, built3 = pb.build_package(cur3, node3)
page3 = built3[0]
check("fitness check rides the desk package",
      "BUILD & FITNESS CHECK (dealsdesk)" in page3
      and "CURRENT BUILD:" in page3)
pb.board_questions_for = _orig_board_qs

subs = pb.subjects_for(
    {"name": "Node Echo — content factory transcode + timetable node "
             "— online and verified",
     "node_key": "gate:build-51-online"})
check("subjects derived from the label",
      subs and subs[0] == "Node Echo" and len(subs) <= 2)

# the research relevance filter keeps noise out of the package
check("filter drops generic-word noise",
      not pb._relevant("Node Zero hub status: 7/7 agents active",
                       "Node Echo"))
check("filter keeps the subject's own record",
      pb._relevant("Echo transcodes via Quick Sync and publishes",
                   "Node Echo"))
check("filter keeps a full-phrase hit",
      pb._relevant("the content factory pipeline plan",
                   "content factory"))

# split_draft without the marker keeps the page whole
p2, e2 = pb.split_draft("WHAT THIS IS:\nJust a page.")
check("no-marker draft passes through", p2 == "WHAT THIS IS:\nJust a page."
      and e2 == [])

# the seats are no longer handed the filing title
src = open(os.path.join(os.path.dirname(__file__),
                        "harness", "worker.py")).read()
check("worker prompts carry no Title line",
      'f"Title: {item.title}' not in src)

print("ALL PASS" if not fails else f"{len(fails)} FAILURES: {fails}")
sys.exit(1 if fails else 0)
