---
name: x99-deal-seeking
description: Use when sourcing cheap X99 dual-socket Xeon boards.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# X99 Deal-Seeking — Sourcing Cheap Multi-Core Worker Nodes

## When to use
Brian is building a fleet of cheap, thread-heavy AI agent worker nodes from used
X99 dual-socket boards + Xeon E5 v3/v4 CPUs (background multi-container inference/
orchestration). Use this skill when evaluating AliExpress/eBay listings so we don't
re-derive fair pricing, brand rankings, chipset verification, or scam patterns.

## Core conclusion (verified via Gemini, Aug 2026)
- **What these nodes ARE for: hosting VP-level Hermes agents** (Oliabo Lead, Real
  Estate Lead, Altair, Meghan CEO, Lyra, TrafficStreemz). These are API-backed
  (DeepSeek/Gemini) and I/O-bound — they need THREADS + RAM, NOT GPU. No GPU,
  no M.2 farm, just cores + ECC RAM + genuine chipset + IPMI.
- **Best CPU: E5-2695 v4** (18C/36T, 120W, Broadwell 14nm, DDR4-2400 native).
  Superior perf/watt/$ vs E5-2699 v3. Pair price $35-50.
- **Best board: Supermicro X10DRi / X10DRL-i** (genuine C612, IPMI, 24/7 rated),
  $110-150 used. Surplus enterprise wins over budget Chinese boards for a fleet.
- **Only budget brand worth considering: HUANANZHI** (models X99-F8D / X99-T8D),
  which often retain genuine C612. Avoid MACHINIST/JINGSHA/KILISRE/unbranded for
  production (recycled chipsets, weak VRM, high failure).

## Fair market prices (2026)
- CPU pairs (used): E5-2699 v3 $65-85; E5-2695 v4 $35-50; E5-2680 v4 $25-35.
- RAM: 64GB (4x16GB) DDR4-2400 ECC RDIMM = $45-60 ($11-15/stick, eBay liquidators).
- Boards: Chinese dual X99 $85-115; Supermicro X10DAL-i/X10DRL-i $110-150 used.
- Coolers: two dual-tower 120mm (Thermalright Peerless Assassin / Silver Soul).
- PSU: 750-850W Gold, dual 8-pin EPS (NO PCIe-to-EPS adapters). Dual v3 = 360-460W wall.

## Brand reliability ranking
1. HUANANZHI (highest, genuine C612 on -F8D/-T8D)
2. MACHINIST (recycled desktop chipsets B85/Q87 on most)
3. JINGSHA (weak VRM cooling, mixed chipset lots)
4. KILISRE (rebadged generics, high failure)
5. Unbranded (highest DOA)

## Chipset verification (the ONE question that settles authenticity)
Ask seller: "Provide lspci -nn Device ID for chipset + photo of bare PCH die
without heatsink."
- Genuine Intel C612 (Wellsburg): `8086:8d44` or `8086:8d47`
- Recycled B85 (Lynx Point): `8086:8c50` / Q87: `8086:8c4e`

## Recycled-chipset telltale signs in a listing
- Fewer than 10x native SATA3 (only 2-4, extra via cheap ASMedia controller).
- M.2 running PCIe 2.0 x4 instead of 3.0 x4.
- "Chipset B85/H81/Q87/C226 sent randomly by batch" disclaimer text.
- S3 sleep/wake non-functional in BIOS.
- Note: memory controller is in the CPU die, not chipset — a B85/Q87 board can
  still run quad-channel DDR4 ONLY if all 4 channels are routed to DIMM slots;
  cheap boards route 2 channels = dual-channel regardless of socket.

## AliExpress "dropdown variant" scam pattern
- Headline shows rich bundle (board + 2x top CPU + 64GB RAM) at low price.
- Lowest price = cheapest SKU (single RAM stick / single low CPU / PCIe card).
- Selecting the real board/kit jumps price to $180-250.
- RAM/SSD variants often "sold out" — the bait that never existed.

## 24/7 failure modes (why budget boards die in fleets)
- VRM thermal throttling (6-8 phase VRMs hit 90C+ under dual-145W continuous load).
- DIMM channel dropouts (cold solder joints).
- PCIe Gen3 -> Gen2 link drops under high bandwidth.
- No IPMI/BMC on budget boards = physical KVM needed for headless ops.

## Networking caveat
No budget Chinese X99 board has 2.5GbE/10GbE natively (all Realtek RTL8111H 1GbE).
Add Intel X520-DA2 or Mellanox ConnectX-3 PCIe NIC for high-speed links.

## Memory counterfeit risk
Buy from US enterprise liquidators (Dell R730/R630, HP Gen9 pulls). Verify label
code: Samsung M393A2G40DB0-CPB / Micron MTA18ASF2G72PDZ-2G3, product code must be
PC4-xxxxR (Registered ECC). Generic AliExpress "Kllisre/Atermiter" listings risk
unbuffered non-ECC or DDR3 mislabels.
