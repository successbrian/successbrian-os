---
name: serendipity-mini-dig-search-quality
description: web_search fallback for mini digs.
tags: [research, serendipity, deep-dig, web-search, fallback]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Serendipity Mini-Dig Search Quality

## The Problem

Generic web_search queries often return broad, low-signal results rather than technical/API evidence needed for verification. This is especially common for niche topics.

## Fallback Chain (use when initial search is weak)

1. **Leverage the capture record as primary evidence.** The `serendipity_captures` table already contains the agent's verified observations (yield rates, platform block status, prospect counts, revenue potential). Extract these as confirmed facts before searching externally.

2. **Run targeted, multi-component queries.** Combine technique + platform + specific artifact.

3. **If web_search remains poor, pivot to direct source retrieval.** Identify authoritative URLs and use `web_extract`. Note: if backend is search-only, this will fail — rely on capture record + domain knowledge.

4. **Triangulate, don't over-claim.** Label each finding as `(verified)`, `(inferred)`, or `(external)`.

## Quick Reference

- **Primary:** Use `serendipity_captures` table first.
- **Secondary:** Targeted queries combining technique + platform + artifact.
- **Fallback:** Direct URL extraction; accept `(inferred)` labels for non-verified claims.