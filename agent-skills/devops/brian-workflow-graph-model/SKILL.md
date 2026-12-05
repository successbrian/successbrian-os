---
name: brian-workflow-graph-model
description: Use when organizing Brian's workflows. Model as a graph.
version: 1.0.0
tags: [graph, taxonomy, workflow, modeling, loop-pass, sbos]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Brian Workflow Graph Model

## The Core Insight (locked 2026-09-12)

Brian's world is a **GRAPH, not a TREE**. This is the single most important thing to
internalize. Months of confusion came from modeling his work as a single-parent
hierarchy when his activities are genuinely multi-purpose.

Every activity he does (blogging, video, email, social, deal sourcing, DealsDesk
itself) is a **NODE** with multiple **EDGES** — it can feed many things AND monetize
in multiple ways at once.

## The Golden Questions (NEVER ask "which bucket")

For ANY activity/item, ask TWO questions instead of one:

1. **What does this FEED?** (its outputs — leads → which revenue streams, intel → which builds)
2. **How does this MONETIZE?** (its revenue paths — affiliate, sales, commissions)

A thing can have MULTIPLE answers to EACH question. Blogging feeds leads AND
monetizes via affiliate. DealsDesk is an operation (price intel → ecosystem builds)
AND has potential revenue (pallet/deal flipping).

## The Anti-Pattern (what broke everything)

- ❌ "Is blogging Revenue or Operations?" — a single-parent TREE question
- ✅ "What does blogging feed, and how does it monetize?" — a GRAPH question
- ❌ Single-parent FK schemas (`initiative_id`, `goal_id`, `project_id`) — they AMPUTATE
  the second purpose the moment a row is written
- ❌ Forcing "one home" per item — Brian's activities have no single home

The confusion COMPOUNDED: each layer (schema → AnythingLLM → documents) read the
previous layer's already-flattened version as truth. Single-parent storage silently
deleted the second purpose, then everything downstream inherited the amputation.

## The Loop-Pass Mandate (Brian, 2026-09-12)

"Make several loop passes through everything we've built. Re-examine every piece.
Keep optimizing. Did I make all the right connections this time? With each
adjustment do a fix. Then re-evaluate again. Loop many many times."

A **pass** = enumerate the multi-purpose nodes → identify where the tree-schema
flattened them → fix the connection → re-evaluate. Repeat indefinitely. Never
assume one pass is enough.

## Schema Implication

To hold a graph, you need a MANY-TO-MANY edge table, not single-parent FKs. An
activity node connects to:
- feeds → (revenue stream / operation / build)
- monetizes → (revenue path)
- depends_on → (gates / prerequisites)
- blocked_by → (gates: revenue gate, space gate, compliance gate)

Priority is then DERIVED from gate state + edge weight (see WSJF / Cost of Delay),
not hand-set. This is why "priority = function of gates" — the two insights connect.

## Known Multi-Purpose Nodes (growing list)

- **Blogging** → feeds: leads; monetizes: affiliate
- **Video creation** → feeds: leads; monetizes: affiliate
- **Email outreach** → feeds: leads; monetizes: (indirect, via streams)
- **Social media promotion** → feeds: leads
- **DealsDesk** → function: price intel (operation); monetizes: pallet/deal flipping (gated)
- **Content factory** → feeds: leads + audience; monetizes: affiliate + ad

## Loop-Pass Procedure

1. Read the graph-model memory note + this skill (never from stale tree assumptions)
2. Enumerate the current nodes (activities, streams, operations, builds)
3. For each node, write its feeds[] and monetizes[] edges
4. Diff against how it's ACTUALLY stored (single-parent = amputation found)
5. Fix the ones ≥90% sure about (autonomy mandate); flag the rest "not 90% sure"
6. Re-evaluate and repeat

## Pitfalls

- Do NOT rebuild the whole schema in one pass — fix one connection, re-evaluate, loop.
- Do NOT re-introduce a single-parent FK. If a thing has two purposes, it needs two edges.
- Brian does NOT fully understand the graph concept himself — explain it in plain
  terms (a web of connections vs a filing cabinet) before asking him to confirm.
- Every "which bucket" question you ask RE-CREATES the tree. Catch yourself and
  rephrase to "feeds what + monetizes how."
