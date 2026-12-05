---
name: hardware-price-breakpoints
description: "Use when finding the hardware price-tier sweet spot."
version: 1.0.0
tags: [hardware, pricing, procurement, breakpoints, colibri, sourcing]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hardware Price-Tier Breakpoints

## Golden Rule — NO HARD-CODED PRICES

This skill (and any analysis it drives) must NEVER contain a dollar figure for
hardware. Prices live in the DATABASE (`dealsdesk.price_reference`). The code below
queries the live DB and computes full-system costs + crossovers. Quote only what the
code returns, WITH its source + fetched date. If the DB is missing or stale, run a
fresh market sweep — never guess, never recall from memory, never read a number off
this page.

## The Code (run these — they query the DB)

1. **Breakpoint engine** — full-system cost + crossover per tier:
   `python3 /home/dealsdesk/scripts/breakpoint_engine.py`

2. **Single component price** — canonical lookup with freshness + source:
   `python3 /home/successbrian/scripts/price_check.py "64GB DDR4 ECC RDIMM"`

3. **Refresh stale prices** — sweep then persist:
   - Scrape: `python3 ~/.hermes/profiles/altair/skills/dealsdesk/picclick-scraping/scripts/picclick_price_search.py "<query>"`
   - Persist: edit the `ROWS` list in `/home/dealsdesk/scripts/ingest_picclick_prices.py`, then run it. It upserts into `price_reference` with `source='picclick'` + `fetched_at=now()`.

## The Tiers (framework — structure only, no prices)

`breakpoint_engine.py` models these sourcing tiers; each is a full-system recipe
(CPU + board + RAM + NVMe + PSU + chassis):

- `e5v4-x99`  — Xeon E5-v4 + budget X99 board (cheapest 64GB capacity)
- `e5v4-x10`  — Xeon E5-v4 + Supermicro X10SRL-F (reliable server board)
- `gold6240`  — Xeon Gold 6240 + LGA3647 board (6-channel)
- `epyc7402p` — EPYC 7402P + H11SSL-i (8-channel, bandwidth ceiling)
- `ddr5-mini-turnkey` — GMKtec M7 Ultra 32GB (turnkey, no DIY)

## Crossover Metrics (what "sweet spot" means)

- **$/GB RAM** → capacity sweet spot (scrapers, DB, WordPress, Colibrì-in-a-pinch)
- **$/core** → CPU-throughput sweet spot
- **$/GB/s memory bandwidth** → inference-speed sweet spot (inference is bandwidth-bound)

The engine prints all three plus the cheapest-64GB node and the EPYC-vs-Gold premium.

## Sourcing Rules (authoritative — see brian-hardware-prefs)

- Turnkey only (RAM + storage included). Barebones = RAM/SSD harvesting scenario only.
- RAM floor 24GB; prefer 32GB+.
- DDR4 machines (E5-v4 / Gold / EPYC) can run Colibrì in a pinch — CPU/RAM-first, SSD-streaming, no GPU.

## Pitfalls

- RAM (DDR4 ECC RDIMM) spiked sharply vs Aug — it is now the dominant line item in any 64GB node. Re-check before assuming old numbers.
- Cheap X99 boards are EXCLUDED (Brian: only high-quality boards definitely rated for 24/7). Use proper Supermicro server boards — the `e5v4-x99` tier was removed for this reason.
- Gold 6240 is no longer "don't bother" — its CPU price collapsed and LGA3647 boards are cheap relative to SP3.
- EPYC wins $/GB/s (bandwidth) but its SP3 board is the priciest of the DIY tiers.
- The `ddr5-mini-turnkey` tier is only 32GB — compare it as a complete system, not per-GB vs the 64GB DIY builds.
- Chassis cost is a fixed estimate in the engine (not yet swept into the DB) — treat it as ±$30-50.
- Category strings in `price_reference` are messy (CPU/cpu/Processors). The engine matches by `component_name ILIKE`, so keep component names consistent when ingesting.
