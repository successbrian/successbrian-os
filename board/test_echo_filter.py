#!/usr/bin/env python3
"""Echo-filter tests (Brian 2026-10-31, capture #710): first-read asks
that merely hand the packet's own QUESTIONS FOR THE JUDGES (or the
clerk's canonical EASY_QUESTIONS) back to the clerk must be dropped;
genuinely new asks must be kept; repeats of an already-recorded ask
for the same item must be dropped as duplicates."""
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..")))

from board.harness.session import (  # noqa: E402
    canonical_easy_questions, filter_first_read_asks, packet_questions)

PACKET = """IN PLAIN WORDS: a tangent about email intake.

QUESTIONS FOR THE JUDGES:
1. Is this connected to a standing goal or launch - which one?
2. What is the smallest next step that would move it?
3. What single piece of research would settle whether it matters?
"""

fails = []


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    if not cond:
        fails.append(name)


qs = packet_questions(PACKET)
check("packet_questions extracts the judges list", len(qs) == 3)

kept, ne, nd, na = filter_first_read_asks(
    ["What is the smallest next step that would move it?"], PACKET, [])
check("exact template echo dropped", kept == [] and ne == 1)

kept, ne, nd, na = filter_first_read_asks(
    ["What is the smallest next step that would move this project forward?"],
    PACKET, [])
check("reworded template echo dropped", kept == [] and ne == 1)

kept, ne, nd, na = filter_first_read_asks(
    ["Does this need Brian himself, or can the ecosystem carry it?"],
    "a packet with no embedded questions", [])
check("canonical easy question dropped even without packet block",
      kept == [] and ne == 1 and len(canonical_easy_questions()) == 7)

kept, ne, nd, na = filter_first_read_asks(
    ["What are the current GotBackup sponsorship numbers this month?"],
    PACKET, [])
check("genuine packet-specific ask kept", len(kept) == 1 and ne == 0)

kept, ne, nd, na = filter_first_read_asks(
    ["Which tier thresholds did Brian set for trusted senders?"],
    PACKET, ["Which tier thresholds did Brian set for trusted senders?"])
check("repeat of an already-recorded ask dropped as duplicate",
      kept == [] and nd == 1)

kept, ne, nd, na = filter_first_read_asks(
    ["When was the machine listing last checked?"],
    PACKET, [],
    resolved_questions=["When was the listing for the machine last checked?"])
check("ask matching a clerk-resolved question dropped as answered",
      kept == [] and na == 1)

kept, ne, nd, na = filter_first_read_asks(
    ["What has never been asked about this item before?"],
    PACKET, [], resolved_questions=["When was the listing last checked?"])
check("unrelated ask survives the resolved filter",
      len(kept) == 1 and na == 0)

print("ALL PASS" if not fails else f"{len(fails)} FAILURES: {fails}")
sys.exit(1 if fails else 0)
