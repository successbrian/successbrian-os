---
name: server-memory-compatibility
description: "Choose/source server RAM: DIMM types, rank limits, quirks."
version: 1.0.0
tags: [hardware, memory, ram, ddr3, ddr4, sourcing, infrastructure]
---

# Server Memory Compatibility & Sourcing

Class-level reference for picking and sourcing server RAM across Brian's fleet: X79 boards (Chinese + Supermicro), HP DL380p Gen8, and future EPYC/DDR4 nodes.

## The one rule that decides everything
The CPU's integrated memory controller AND the board's BIOS jointly decide what RAM POSTs. A Xeon E5 supports registered memory; the same LGA 2011 socket's consumer i7 does not. Never answer "what RAM does this board take" without knowing BOTH the CPU family AND whether the board BIOS implements registered/LRDIMM init. Chinese boards are the classic gotcha: the CPU supports it, the BIOS doesn't.

## DIMM types
- **UDIMM** (unbuffered, non-ECC): consumer i7 (Sandy/Ivy Bridge-E) X79 only. No 32GB UDIMM exists. 16GB UDIMM = rare/expensive; 8GB = realistic ceiling.
- **RDIMM** (registered ECC): Xeon E5 v1/v2 native. 32GB DDR3 RDIMM = 4Rx4 quad-rank.
- **LRDIMM** (load-reduced, has an iMB buffer chip): the buffer must be initialized by the BIOS over SMBus at POST. NOT supported on Chinese X79 boards (hacked consumer BIOS); supported on Supermicro X9 / HP DL380p Gen8. Only buy LRDIMM when you need 3 DIMMs/channel density — pointless at 1 DIMM/channel.

## Rank limits → capacity ceilings (E5-2600 v2)
Memory controller caps ~8 ranks/channel.
- 32GB RDIMM = 4Rx4 (quad-rank) → max 2 DIMMs/channel → 8/CPU → 16/server = **512GB max**.
- 24 sticks (3/channel = 768GB) requires **LRDIMM** (presents 2 ranks electrically).
- 16GB RDIMM = 2Rx4 (dual-rank) → 3/channel OK (24×16GB = 384GB).

## Board quirks
- **Chinese 4-DIMM X79** ("Dual CPU ... DDR3 128GB Four Channel" listings): 4 slots, effectively single-socket (the "Dual CPU" text is fluff). No LRDIMM. 32GB RDIMM = maybe (BIOS-dependent); 16GB RDIMM = likely ceiling if it takes registered at all; many are UDIMM-only → 8GB. POST-test ONE stick before buying a lot — the "128GB" spec implies 32GB support but don't trust it.
- **HP DL380p Gen8** (24 slots): supports RDIMM + LRDIMM. Non-HP sticks → "not HP SmartMemory" POST warning + possible F1 prompt (suppress in RBSU → Server Availability → POST F1 prompt = Delay/Disable); may run one notch slower. Don't mix RDIMM and LRDIMM in one server.

## Sourcing matching sets
- Buy ONE part number per order from a US server reseller (ServerMonkey, TechMikeNY, ServerSupply, Bargain Hardware) or eBay decommissioner lots (savemyserver, serverparts4less, ITrenew). Never mix part numbers.
- 32GB DDR3 4Rx4 workhorse part numbers: Samsung M393B4G70BM0, Hynix HMT84GR7AFR4A-PB, Micron MT36KSF4G72PZ-1G6.
- China "new" DDR3 = re-marked recycled ICs (fake Samsung/Hynix silkscreen, mixed chips/ranks under one sticker) — fatal for matching sets. The US de minimis exemption for China ended May 2025, so every China package now gets tariffed (peak 145%, negotiated down but still stacking with the 20% fentanyl + Section 301). Not competitive for genuine matched sets.

## Pricing (eBay sold sweep)
- Sold prices come from the Browse API `filter=soldItems:true`, NOT web scraping — eBay bot-blocks browsers on search URLs.
- 429 on the search call (even after OAuth token succeeds) = the shared app's daily quota is exhausted, not a transient throttle — reschedule after ~2am CDT reset; don't tight-retry. Multiple credential pairs live in scripts/; several 401, one is valid — try them in sequence.
- **Rank-notation trap**: "4Rx4"/"2Rx4" is RANK, not quantity. A lot-detection regex without `\b` before "x" misreads "4Rx4" as "x4" and divides every quad-rank price by 4. Working pattern: `(\d+)\s*x\s*32|\bx\s*(\d+)\b|lot\s+of\s+(\d+)|set\s+of\s+(\d+)|\b(\d+)\s*(?:pcs?|pieces|sticks|modules)\b`.

## Verify before you ask Brian
Query `inv_builds.spec_json` / `components` / `notes` (and `price_reference`) BEFORE asking Brian for a CPU/board/RAM spec — it's usually already recorded. Asking him to restate what's in the DB is a repeated frustration trigger.

## Pitfalls
- Don't conflate rank notation with quantity when scraping RAM prices.
- Don't trust a Chinese board's advertised "128GB" to imply 32GB-stick support.
- Don't mix RDIMM + LRDIMM in the same server.
- Stale price_reference (>30 days) is not a buy signal — refresh via a live sold sweep first.
- 32GB DDR3 RDIMM runs ~1333MHz (quad-rank penalty) vs 1600/1866 for dual-rank — expected, not a fault.

## References
- references/x79-ddr3-32gb-findings.md — Sep 2026 X79 32GB sourcing session: fleet context, pricing state, sweep script locations.
