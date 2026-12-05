---
name: server-memory-sourcing
description: Source/price used server DDR3/DDR4 RDIMM/LRDIMM.
version: 1.0.0
tags: [procurement, hardware, memory, sourcing, pricing, ddr3, ddr4]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Server Memory Sourcing

## When to use
Buying, pricing, or planning RAM for the X79 fleet, DL380p Gen8, or any used server — especially deciding RDIMM vs LRDIMM vs UDIMM, 16GB vs 32GB sticks, or finding a consistent matching-set source.

## Query the DB BEFORE asking Brian (he corrected this twice)
Hardware specs live in `inv_builds.spec_json` (cpu/ram/motherboard); pricing in `dealsdesk.price_reference`. Brian pastes Gemini photos/descriptions + prices into these tables and expects you to READ them back, not ask him to repeat. ("do you seriously not know which CPU? you just told me you see 16 in inventory.") Query first, then talk.

## Domain facts (get these right or you buy wrong sticks)
- 32GB DDR3 exists ONLY as RDIMM or LRDIMM. No 32GB unbuffered (UDIMM) DDR3 exists.
- 16GB DDR3: RDIMM (2Rx4, cheap/abundant) or UDIMM (rare, $60-100+).
- Rank notation is NOT a quantity: "4Rx4"/"2Rx4"/"1Rx8" = rank + DRAM width, not "x4 sticks". A lot-parser must treat "4Rx4" as a single stick (shipped a regex that read it as 4 sticks — bug).
- LRDIMM has an iMB buffer chip needing server-grade BIOS init. Chinese X79 boards will NOT POST LRDIMM; genuine Supermicro/Dell/HP E5 boards will.
- E5-2600 v2 caps 8 ranks/channel → 32GB quad-rank RDIMM = 2 DIMMs/channel (16/server = 512GB max). 24×32GB (768GB) needs LRDIMM (3/channel). Consumer i7 LGA2011 = UDIMM only, no registered at all.

## Platform matrix
| Board | CPU | Registered DDR3 | 32GB stick |
|---|---|---|---|
| Chinese X79 4-slot | E5-2650 v2 | maybe (BIOS-dependent) | RDIMM maybe, LRDIMM NO |
| Supermicro X9DR3-F | E5 v2 | yes | RDIMM + LRDIMM |
| DL380p Gen8 (24-slot) | E5-2670 v2 | yes | 512GB RDIMM / 768GB LRDIMM |

## Sourcing reality (Sep 2026)
- ITAD vendors AGED OUT of DDR3: TechMikeNY 750 products = 1 DDR3 item; Water Panther = 0. Their direct sites now carry DDR4/DDR5. (ServerMonkey/ServerSupply bot-block as of Sep 2026 — may change.)
- 32GB DDR3 RDIMM 4Rx4 is end-of-life long-tail. Primary supply = eBay (decommissioners' stores + small resellers). Matching sets = one lot, one part number (Samsung M393B4G70BM0 / Hynix HMT84GR7AFR4A / Micron MT36KSF4G72PZ), one seller, one order.
- China "new" 32GB DDR3 = recycled/re-marked (counterfeit Samsung/Hynix labels). De minimis exemption gone (May 2025) so every CN package is tariffed. Not competitive for genuine matching sets.
- Live asking (PicClick mirror): 32GB DDR3 RDIMM 4Rx4 ~$19-40/stick; LRDIMM ~$35-38.

## Non-eBay price fallback chain (when eBay Browse API 429s)
1. eBay Browse API `filter=soldItems:true` — works but daily quota is burned by the sweep crons mid-day (429). Only working credential: client `BrianLat-aiprofit-PRD-d0ac58d5e-594f21b8` + secret `PRD-4748874c5ed1-...`.
2. PicClick (eBay mirror, no key): `https://picclick.com/?q=<terms>` — scrape title+price via `\$\s?([0-9]+\.[0-9]{2})`. Live asking, not sold.
3. Shopify ITAD stores expose `products.json?limit=250&page=N` (no auth) — good for catalog-presence checks.
4. SearXNG Node Zero `http://100.118.196.66:8888/search?q=...&format=json` — works but tokenizes part numbers to manufacturer names (consumer junk); use for generic discovery, not part-number pricing.

## Pitfalls
- PicClick shows ASKING prices, not sold — tag source accordingly in price_reference.
- Don't mix RDIMM + LRDIMM in the same server, nor quad-rank + dual-rank in the same channel.
