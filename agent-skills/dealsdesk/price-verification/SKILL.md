---
name: price-verification
description: "Use when quoting a price. Run price_check.py, never memory."
version: 1.0.0
tags: [pricing, dealsdesk, hardware, verification]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Price Verification — Never From Memory

## Trigger
Brian asks for a price, a build cost, or "what does X cost" for ANY hardware component
(RAM, SSD, HDD, CPU, GPU, motherboard, server, etc.).

## Hard rule
NEVER quote a price from memory or training data. Prices go stale fast and a wrong
number erodes trust. Every price must come from the live DealsDesk data.

## Steps
1. Run: `PGPASSFILE=~/.pgpass python3 /home/successbrian/scripts/price_check.py "<component>"`
   (add `--ram` for RAM-specific lookups).
2. It queries dealsdesk.price_reference (canonical), supplier_inventory (live listings),
   and ram_price_trends (history) — each with avg/min/max + source + fetched_at.
3. CHECK FRESHNESS: fetched_at > 7 days = STALE; > 14 days = VERY STALE. Do NOT quote a
   stale price as current — say "last tracked $X on <date>, needs a fresh sweep."
4. If NO DATA: say so explicitly and run a market sweep (picclick/ebay) to populate the
   DB — do NOT guess.

## Quote format
Always include source + fetched date: "$36.50 avg (min $34.99/max $37.99), picclick, Sep 10."

## Pitfalls
- Training data is ALWAYS stale for prices — never trust it, ever.
- ram_price_trends may lag; prefer price_reference + supplier_inventory (more recent).
- If the component is untracked, add it to price_reference via a market sweep BEFORE quoting.
