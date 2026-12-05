---
name: brian-hardware-prefs
description: Brian's hardware preferences and rules discovered through sessions
version: 1.0.0
tags: [hardware, preferences, decisions]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Brian's Hardware Preferences

## AOOSTAR Positioning (READ FIRST — revenue-critical)

Brian coaches clients to buy ~$500 AOOSTAR inference nodes. For his CLIENTS this is a major purchase — often saved up for over a month, and it's likely the nicest hardware they own (it runs circles around their laptop and phone). NEVER call it "cheap", "junk box", "consumer junk", or any dismissive term — that disparages a client's biggest purchase and deeply offends them. Brian makes little on the hardware itself; the point is respecting the client, not protecting margin. Frame the AOOSTAR as a capable dedicated AI inference node. (Corrected Sep 16 2026.)

## Fact vs Opinion — time-out factors (READ FIRST)

Brian's knowledge rule (Sep 16 2026): split everything into STABLE FACTS vs VOLATILE OPINIONS. FACTS = hardware specs (DDR/CPU speeds, sockets, silicon limits) — rarely change, keep long/no expiry. OPINIONS = preferences, pricing logic, "what's best right now" (e.g. accepting LPDDR) — change with the market, need SHORT expiry + re-verify. NEVER pin Brian to a past OPINION as if it were permanent. Apply this to second_brain / AnythingLLM / brian_decisions: opinion data points carry time-out factors.

## LPDDR stance (volatile — re-verify)

Brian now ACCEPTS LPDDR (was: avoid, soldered = no upgrade). Why: for CPU inference, bandwidth (MT/s) is the bottleneck, LPDDR5-6400+ delivers more than DDR5 SODIMM, and LPDDR is currently cheaper (DDR4/DDR5 DIMM prices spiked). Floor: 6400+ MT/s = LPDDR5/LPDDR5X (7500-8533). FACT: LPDDR4 caps at 4266 MT/s — "6400+ LPDDR4" doesn't exist. Still wants DIMM RAM/SSD harvesting + upgrade paths where they exist. OPINION — re-verify ~30 days.

## Sourcing direction: 32GB+ / DDR4 can run Colibrì (Sep 2026)

Brian's sourcing is moving strongly toward 32GB machines. Key insight: DDR4 machines
(E5-v4 Xeon servers, old desktops, cheap office PCs) with 32-64GB RAM can run Colibrì
in a pinch/bind — Colibrì is CPU/RAM-first + SSD-streaming, NO GPU needed. So cheap
DDR4 is NOT just for scrapers/WordPress/DB; it is a viable Colibrì inference fallback.
When sourcing inference nodes, lean 32GB+. A $15 E5-2680 v4 + DDR4 board with 64GB is
a legitimate frontier-model box via Colibrì, not a scraper-only box.

Acquisition rules (turnkey-only, no-SSD, 24GB floor, model→RAM) are hard-coded in
DealsDesk code — see `references/dealsdesk-acquisition-rules.md` (turnkey_policy.py +
model_ram_requirements.py; harvesting via DEALSDESK_HARVESTING=1, floor via DEALSDESK_MIN_RAM).

## Sep 16 2026 sourcing corrections (fresh PicClick sweep)

- **DDR4 ECC RDIMM spiked ~3× since Aug** (64GB now ~$225-280, was ~$70). The old "~$340-390 E5-v4 build" is now ~$535-630; RAM is the dominant line item in any 64GB node. Re-check before quoting old build costs.
- **Complete used enterprise rackmounts beat DIY — but only FULLY BOOTABLE ones count.** A "no RAM / no HDD" chassis is BARE = same as barebones = NOT acceptable outside a harvesting scenario. Factor EVERYTHING to make it bootable + runnable (RAM-to-target + boot SSD + drive caddies + RAID controller / iDRAC license if missing) before comparing — never lead with the bare-chassis price as the "deal." (Brian corrected this twice: mini-PC barebones, then no-RAM servers — Sep 16 2026.)

## Board quality: 24/7-rated only (Sep 2026)

Brian will NOT buy cheap X99 boards (AliExpress-style consumer/gaming boards) unless
they are genuinely high quality AND definitely rated for 24/7 operation. Default to
proper server boards (Supermicro X10/X11, etc.) which are 24/7-rated. Cheap consumer
X99 boards are a reliability gamble — excluded from sourcing.

## Build targets (Sep 2026)

Brian's decision: build at least TWO AI-inference machines for always-in-RAM big models —
one **512GB** and one **1024GB (1TB)**. These hold big MoE models fully in RAM (no Colibri
SSD streaming): DeepSeek V4 Flash 284B, GLM-5.2 744B, MiniMax-class, Kimi K3. Platform:
dual Gold 6240, 24 DIMM slots (R640/R740). 512GB = 8x64GB, 1TB = 16x64GB LRDIMM. RAM is
the dominant cost. Iterate past 1TB as limits reveal.

Price-tier breakpoints + full-system costing methodology (bootable cost, turnkey filter,
full-residency vs Colibri streaming, MoE capacity-bound): `references/price-tier-breakpoints-sep2026.md`.
Breakpoints are computed by `breakpoint_engine.py` (queries the live DB) — never hard-code prices.

## Sizing Philosophy (READ FIRST)

- **Brian sizes for SYSTEM RAM, not GPU cards.** He runs models on RAM routinely. Always answer hardware questions RAM-first.
- **Zero 8GB cards owned, never buying any.** 12GB is the hard minimum on any card (16GB+ for future-proofing).
- **Only mention VRAM/cards when explicitly asked.** Default every model-size question to a system-RAM number.
- **All fleet models run local/self-hosted.** "On-device" is not a differentiator — everything runs on Brian's own hardware/RAM. Never label a model "on-device" as if others are off-device.

## Model Quality / Quantization (READ FIRST)

- **Quality is #1.** Brian does NOT run Q4 lightly. Default to Q8 (near-lossless) or higher; never propose Q4 without an explicit, quantified reason.
- **Q8_0 is near-lossless** — ~0% perceptible loss for conversational/nurture/email/scoring jobs, ~0-2% on hard math/code reasoning (mostly within noise). The real quality cliff starts at Q4_K and below, NOT at Q8.
- **bf16 is NOT the quality ceiling** — bf16 keeps only 7 mantissa bits; fp16 keeps 10. fp16 > bf16 for weight precision, and Q8_0 sits essentially level with fp16 in practice.
- **CPU speed delta (RAM-first):** Q8 vs fp16/bf16 is ~1.5-2x faster tokens/sec (memory-bandwidth bound); weights ~2x smaller.
- **When asked "% loss vs speed gain" from a quant drop:** give honest task-dependent ranges, never a fabricated single percentage. A brand-new model has no published quant benchmark — say so rather than invent one.

## Platform Rules

- **NEVER spec EPYC 7xx1 (Naples)** — Brian avoids the entire Naples line
- **EPYC 7xx2 (Rome) is the floor** — 7402P at $42.73 (bulk) and 7402 at $49.00 are the sweet spots
- **All Rome chips share the same I/O die** — $45 7252 = same memory controller & PCIe as $600 7742
- **For inference, CPU is just a PCIe controller** — don't overspend on CPU
- **For dual-socket, need non-P SKUs** — P-series (7402P etc.) are single-socket only

## GPU Rules

- **Minimum VRAM: 12GB+ now, moving to 16GB+ minimum** — Brian rejects 8GB GPUs entirely, demands ≥12GB currently with planned increase to ≥16GB for future-proofing.
- **Preference for AMD GPUs** — Brian likes AMD RX 7900 XTX for performance/watt, open to mixing AMD/NVIDIA for workload splitting, and prefers power-efficient options that fit within single 750W PSU constraints.
- **Power efficiency through capping** — Willing to underclock GPUs and lock CPUs at base clock (no turbo) to stay within power envelope while maintaining acceptable performance for 24/7 workloads.
- **Heterogeneous GPU approach** — Different GPUs can be optimized for different AI tasks (e.g., one GPU for LLM inference, another for vision work) rather than requiring identical cards.
- **Legacy options still noted:** X79 GPU nodes historically used Tesla M40 24GB; Titan X Pascal 12GB at $150 enabled dense 2U builds; M40 vs Titan X tradeoff involved cost vs density considerations.
- **Target: 2 GPUs per single-socket node for inference** — With power caps and VRAM focus, two high-capacity GPUs better serve current workloads than four lower-capacity cards.

## Mini PC Inference Nodes (Aug 2026 — target spec)

Brian is buying 2 mini PCs for local penny/morpheus inference. **TARGET SPEC (always):**
- **CPU:** Ryzen 7 8845HS (Hawk Point) or Ryzen 9 7940HS — NOT older 7840HS
- **GPU:** Radeon 780M (12 CU RDNA 3) — this is the iGPU, NOT discrete
- **RAM:** 32GB — DDR5-5600 OR LPDDR5x-7500 (both acceptable)
- **OCuLink** (PCIe x4) — critical for future eGPU
- **2x 2.5GbE** (Intel I226-V)
- **USB4** (at least 1 port)
- **1TB+ NVMe** + **free M.2 slot**
- **Track RAM tiers:** 16GB, 24GB, 32GB, 64GB, 96GB, 128GB

**Candidate models (Aug 2026):** AOOSTAR G-FD7 (~$580), GMKtec K12 (~$580-620), Firebat T8A (~$540-580). Beelink SER8 has NO OCuLink (score lower). Avoid Minisforum UM790 Pro (older 7840HS).

### CRITICAL correction (Aug 2026)
- **8845HS mini PCs use SOLDERED LPDDR5x-7500 — NOT SODIMM slots.** No upgrade path. "32GB DDR5 SODIMM" does not exist on 8845HS. LPDDR5x-7500 > DDR5-6400 for inference bandwidth anyway.
- **2TB NVMe is $100-160** (SN770 ~$110-125, SN850X ~$140-160), NOT $80. DIY (buy 1TB + add 2TB) saves only ~$30-80 vs pre-configured.
- **Buying pre-configured is NOT more expensive than barebones + DIY RAM/NVMe.** Volume pricing makes pre-built equal or cheaper, plus full-unit warranty and zero install time. **NEVER present barebones as an offer UNLESS Brian has explicitly flagged a RAM/SSD harvesting scenario — barebones are NOT ACCEPTABLE otherwise.** He does not want to source/install RAM + storage himself. Default to TURNKEY (RAM + storage included) always, in every hardware list, price anchor, and recommendation. (Hard rule, Sep 16 2026.)

## Sep 2026 — RAM-tier buying focus + Colibrì (frontier MoE on affordable boxes)

- **New focus (Sep 16 2026):** Brian buys machines AT a RAM tier (32/64/96/128GB as-shipped), NOT cheap-and-upgrade. So **LPDDR is now ACCEPTABLE** — soldered only matters if you planned to grow it. The old "no LPDDR" rule was upgrade-path-based and no longer applies.
- **Ideal inference-node spec:** OCuLink + 2.5GbE + 2+ NVMe M.2 + 32GB RAM or higher. DDR4, DDR5, and LPDDR all fine.
- **Colibrì (JustVugg/colibri)** is the flagship workload: pure-C MoE engine streams expert weights from NVMe, runs GLM-5.2/5.3 (744B) up to Kimi K3 (2.8T) with no GPU. A 24GB AOOSTAR 6850H runs the 744B "comfortably" (16GB min). Full roster, install/run, Vulkan/AMD iGPU backend, Lumabri swarm: `references/colibri-frontier-inference.md`.
- **Strategic why:** Colibrì-on-AOOSTAR is the physical demo of Brian's thesis — frontier AI, private, no API fees, on hardware a client can actually afford. Anchor Colibrì work to the demo/credibility goal, not the spec sheet.

## Deal Grading Thresholds (Aug 2026 — Brian's simplified 3-tier)

| Grade | discount_pct range |
|-------|-------------------|
| **Insane** | 70% – 99.99% |
| **Steal** | 50% – 69.99% |
| **Deal** | 10% – 49.99% |
| **Archived** | < 10% (not an active listing) |

- 100% discount can't exist (assume cap ~99.99%).
- **RAM stick filter: DROP anything < 16GB per stick.** "2x8GB = 16GB" is the floor (kept). 4GB, 8GB, 2x4GB, 12GB sticks are all dropped regardless of discount.
- **Drop I/O Shields entirely** (all price points) — Brian won't buy them.
- **Drop EPS 12V / riser power cables** for Dell PowerEdge/Precision — Brian doesn't own those servers.

## Verifying External-LLM Hardware Claims (Gemini Pro)

Brian researches hardware via Gemini Pro + Amazon and pastes findings back for verification. **NEVER repeat Gemini's specs as fact — verify each model against the manufacturer's own site first.** Gemini confidently hallucinates on obscure Chinese mini-PC/NAS boxes. Observed Sep 2026:
- **Hallucinated SKUs** — "BOSGAME P4 (Ryzen 7 5700U)" does not exist; BOSGAME's real line is DDR5 (P3/M4/M5).
- **Wrong CPU** — AOOSTAR R7 reported as 5700U, actually 5825U.
- **Inflated RAM cap** — claimed PELADN WO4 "official 64GB"; Peladn's own page says 32GB.
- **Confident corrections that are still wrong** — after being called out, Gemini "corrected" specs without a source.

**Three-way check for any mini-PC spec claim:**
1. **RAM cap — CPU vs board vs marketing.** CPU memory controller (authoritative, e.g. CPU-World) vs manufacturer spec sheet (conservative) vs Amazon copy (often wrong). Only trust 64GB if the manufacturer explicitly lists it.
2. **Memory speed — shipped vs supported.** A box "ships 2666" can still run 3200 if the controller supports it (5600H/5825U do). Shipped RAM is usually the cheapest stick, not the ceiling.
3. **Verify on the manufacturer site directly** (browser), not search — SearXNG returns garbage for niche brands; Amazon/3rd-party copy is unreliable. CPU-World is the good authoritative spec source for memory-controller limits.

## DDR4 SODIMM Scraper-Fleet Taxonomy (Sep 2026)

Brian is standardizing a DDR4 scraper fleet. Target: DDR4-3200 SODIMM, dual 2.5GbE, 2x NVMe if possible, 2.5" SATA III highly desired, barebones preferred. **This hardware lives in NAS/industrial/router chassis, NOT consumer mini PCs** (Beelink SER5, Minisforum UM560XT, Getorli, PELADN WO4 are mostly single-NIC or 2.5+1G split).

- **AOOSTAR R7 (5825U, 2-bay NAS) — ~$289 barebones** — verified winner: 2x SODIMM DDR4-3200 (64GB), dual 2.5GbE i226-V, 2x M.2 NVMe + 2x SATA bays, 8C/16T. Confirmed live on aoostar.com.
- **AOOSTAR WTR Pro (5825U, 4-bay NAS) — ~$379** — storage-dense variant.
- **⚠️ AOOSTAR 5825U line has a documented Linux SATA bug.** The WTR Pro listing discloses, verbatim: "Under sustained heavy-load in Linux, SATA link power management may cause speed reduction or CRC errors on certain drive bays." CRC = silent data-corruption risk on a 24/7 Linux node. The R7 page does NOT carry this warning, but the R7 and WTR Pro share the same 5825U platform — absence on the R7 page ≠ the issue is absent. The official fix is a udev rule to lock SATA at 6Gbps. Apply it from day one as insurance, or note that scraper nodes writing to PostgreSQL over the network barely touch local SATA so the risk to actual data is near-zero. **Full fix + udev rule + verified pricing ladder: `references/aoostar-5825u-linux-sata-fix.md`.**
- **⚠️ The $289 R7 ships from EU, not US.** The aoostar.com page copy said "German/US warehouse" but the cart's shipping origin is Germany. US Amazon does NOT stock the 2-bay R7 — searching "AOOSTAR R7 5825U" on Amazon US returns only the 4-bay WTR Pro ($359-399) and a power adapter. Always confirm shipping origin in the cart, not the marketing copy, before quoting a price as "US-available."
- **Topton / CWWK fanless router boxes** — quad 2.5GbE i226-V, DDR4 SODIMM. Real category; verify the specific 5825U model + price on the actual site before trusting any number.
- **USB 2.5GbE fallback** (if stuck with single-NIC): Realtek RTL8156B chipset, ~$25-35, Linux-native CDC-NCM, sustains ~2.37 Gbps at ~1-1.5% CPU overhead.

## Node Access

- **Gamma (100.118.196.67): SSH BLOCKED by design** — never report as "offline" from SSH failure
- **Zero (100.118.196.66, srv1485029):** Hosts A2A hub + SearXNG + commerce scrapers (eBay, Craigslist). Root SSH works via `~/.ssh/altair_nodezero` key on K11-Alpha. Mavity-Zero runs here.
- **Alpha (100.118.53.47):** K11, this machine, has Tailscale exit node

## K11 GPU Reality (Aug 2026)

- **Both K11-Alpha and K11-Bravo have Radeon 780M integrated graphics ONLY.** No discrete NVIDIA GPU. No RTX 3060. Phoenix3 (AMD) is the only VGA controller.
- **Ollama runs 100% CPU on K11** — the 780M iGPU is not currently accelerating inference.
- **Do not assume GPU acceleration on K11 nodes.** Verify with `lspci | grep -i vga` and `ollama ps` before claiming GPU capability.
- **DL380 #2 (40 threads, 128GB) may be the stronger CPU inference box** — more cores, more RAM than K11 (16 threads, 90GB).
- **DL380 #2 is DDR3 (NOT DDR4)** — E5-2600 v2 era, quad-channel DDR3-1600. Effective ~40-50GB/s (comparable to DDR4 dual-channel). K11's RAM type: verify before citing, don't assume DDR4.
- **⚠️ TWO DL380s total, 128GB RAM EACH, NO GPUs — no 4×4090s, no 768GB RAM (corrected Sep 29 2026).** Any "4×4090 + 768GB" claim about the DL380s is a stale assumption Brian explicitly corrected. Neither DL380 runs a 150B model or 48GB-VRAM MoE; they are CPU/RAM-only inference boxes at 128GB.

## Suppliers

- **Core 4 Solutions (Eden Prairie, MN):** 20 minutes from Chaska. 18.7K eBay items, 99.9% positive. Enterprise ITAD. EPYC 7402 @ $49.95 (95 sold), E5-2680 V4 @ $20, Supermicro 920W PSU @ $29. Direct pickup possible — no shipping, off-eBay deals.
- **wheelerdealerinc (Lawrenceville, GA):** 42K items, 99.9%. EPYC 7402P @ $42.73 bulk. 5 available, 9 sold.
- **Supplier inventory scraper:** `dealsdesk.supplier_inventory` table, cron every 6hr. Auto-feeds `price_reference` on new lows.

## Database / Workflow Rules (CRITICAL)

- **NEVER create .md files for tracking.** All knowledge goes into `ecosystem_central` PostgreSQL or AnythingLLM workspaces. Build tracking → `dealsdesk.builds`. Pricing → `dealsdesk.price_reference`. Suppliers → `public.supplier_crm`.
- **Always query the database first.** Before guessing a price, check `dealsdesk.price_reference`. Before spec'ing a build, check `dealsdesk.builds`. Before citing a supplier, check `public.supplier_crm`.
- **Test data is not real data.** If a price seems wrong, check the source and date. Gemini Pro prices are tagged. Brian prices are tagged. Stale/undated data gets deleted.
- **Build tracker:** `SELECT * FROM dealsdesk.builds ORDER BY priority, id;` — single source of truth
- **Price reference:** `SELECT * FROM dealsdesk.price_reference WHERE source = 'Gemini Pro' ORDER BY fetched_at DESC;`
- **NEVER send outreach without Brian's explicit approval.** Drafts only. Outreach activities log as 'draft' status until Brian says send.

## Evaluation Framing — BUILD first, don't assume "sell"

- **Brian is BUILDING infrastructure, not flipping/stripping parts for profit.** When he proposes a two-box or part-consolidation plan (e.g. "buy two, pull one stick out to upgrade the other, fill the empty one later"), that is a *build-consolidation move*, NOT a resale/arbitrage play. Evaluate it as such — lead with whether the base hardware is right for the workload and what the upgrade ceiling is, NOT "what's the pulled part worth on eBay." He corrected this twice in one session (Sep 12 2026).
- **Part-value corrections still matter, but on the BUILD cost side.** When a cited part value is inflated (e.g. "$85-90 for a 16GB DDR4-2400 SODIMM"), correct it so he buys the right RAM *cheaply later* — not so he can flip it. Reframe the number as "what you'll pay to complete the build," never "what you'd net selling it."
- **Amazon list price ≠ clearing price.** Third-party Amazon sellers list commodity DDR4 at 2-3x real value (single 16GB DDR4-2400 SODIMM lists ~$85-90 but clears $25-35 new / $15-25 used; a 32GB 2x16 kit clears $60-80). Anchor any part-value claim to the used/eBay pull market — the market Brian actually transacts in.

## DDR4 mini PC RAM ceiling by generation (RAM-first)

- **HP ProDesk 400 G7 form-factor gotcha (SFF vs Mini changes the RAM).** Same i5-10500, but SFF = 4 UDIMM slots (desktop RAM, 128GB max) while Mini (1L) = 2 SODIMM slots (laptop RAM, 64GB max). Confirm the physical size before speccing RAM — reseller titles say "SFF" even when the unit is a Mini. SODIMM DDR4-2666 was actually CHEAPER than UDIMM ($91-102 vs $109-130 for 32GB, PicClick Sep 2026). Full verified pricing ladder + the turnkey-vs-upgrade value math: `references/mini-pc-sff-procurement-2026-09-12.md`.

- **Picasso (Ryzen 3000U, e.g. 3500U/3501U): DDR4-2400 hard cap, 32GB max (2x16GB).** The memory controller is the wall — faster sticks just downclock to 2400. This is a fixed silicon limit, not a BIOS setting.
- **Renoir (4000U) and Cezanne (5000U/5000H, e.g. 5500U/5700U/5600H): DDR4-3200, 64GB max (2x32GB).** The 2400→3200 jump happened at Renoir; Picasso never got it.
- **Zen (2000U) also 2400.** Bottom of the ladder.
- **For inference, CHANNELS beat stick speed.** Dual-channel DDR4-2400 ≈ 38 GB/s; quad-channel E5-2650 v2 (DDR3-1866) ≈ 60 GB/s; E5-2650 v4 (DDR4-2400 quad) ≈ 77 GB/s. A dual-channel mini PC at any DDR4 speed loses to quad-channel server chips. (Note: Brian's fleet is E5-2650 **v2**/DDR3, NOT v4 — there is no v4 in inv_builds.)
- **Cheap mini PCs ship RAM at the bottom of spec.** A Cezanne 5600H box may ship 2666MHz even though the CPU supports 3200. Don't assume the shipped stick matches the controller ceiling — check the actual stick speed before buying upgrades.

## Workload-Class Disambiguation — match platform to workload, not to "AI" (Sep 2026)

Brian's RAM-first philosophy applies to **inference**, NOT to every workload. Before spec'ing any hardware, classify the workload first — this session he spent hours pricing EPYC for a scraper/DB/web need that a $0 existing box already covers.

- **Inference / LLM = memory-BANDWIDTH-bound.** Channels matter. EPYC Rome (8ch DDR4-3200 ≈ 204 GB/s) is the only justified big spend. CPU is just a PCIe controller — don't overspend on it.
- **Scrapers + database + web hosting = core-count + RAM-capacity + I/O bound. NOT bandwidth-bound.** 4-channel DDR4-2400 (~77 GB/s) is irrelevant here; you will never bandwidth-limit a scraper/Postgres/web node. Cheap used E5-2650 v4 (12C/24T) or an existing SFF wins every time. Do NOT spec EPYC for this — you'd be paying the ~$800 board tax for bandwidth the workload never touches.
- **Platform bandwidth ladder (RAM-first, for when it DOES matter):** E5-2650 v4 quad-DDR4-2400 ≈ 77 GB/s → Xeon Gold 62xx 6ch ≈ 130 GB/s → EPYC 7402 8ch DDR4-3200 ≈ 204 GB/s. **Gold 62xx was the "don't bother" — now competitive (Sep 16 2026).** Gold 6240 CPU collapsed to ~$23-31 and LGA3647 boards dropped to ~$149-250 (now cheaper than SP3), so Gold is no longer the worst price-per-bandwidth — it sits between E5-v4 and EPYC with more cores + 2 more channels than E5-v4 for a modest premium. Rome is still the bandwidth value answer ($/GB/s); E5 v4 is the budget floor; Gold is the new middle tier. Re-run breakpoint_engine.py for live numbers.
- **Cheap scraper/DB/web node = ~$340-390 E5-2650 v4 build** (CPU ~$20-40 + Supermicro X10SRL-F ~$150-180 + 64GB DDR4-2400 ECC RDIMM ~$70 + PSU/case/NVMe ~$100). 12C/24T, far more than enough, a third of the EPYC board cost alone.

### 4 DIMM slots ≠ more bandwidth (capacity vs channels)

- A mainstream 4-slot DDR4 desktop is **dual channel** (2 DIMMs/channel), NOT quad. So 4 slots = more CAPACITY (up to 128GB via 4x32GB), same bandwidth.
- **DDR4 4-slot capacity ceiling:** 128GB (4x32GB). The "64GB cap" is the conservative *official* number on Intel 6th-9th gen; 128GB works in practice on most boards, and is officially supported on 10th-gen+ (Comet Lake) and AM4.
- **Quad channel** (8 slots) only on HEDT/Xeon-E5 — more capacity AND more bandwidth.
- **Brian already owns 3x HP ProDesk 400 G7** (i5-10500 Comet Lake, 4 DIMM slots → 128GB capable) sitting in inv_builds. For scraper/DB/web, the answer is usually "deploy an existing ProDesk 400 G7" ($0), not "buy a new machine." Check `inv_builds` for what's already on the bench before proposing any purchase.\n- **⚠️ `inv_builds` RAM is ASPIRATIONAL, not actual — verify before quoting (Sep 2026).** The 3 ProDesk 400 G7 rows record `"ram": "64GB DDR4 (2x32GB)"` but Brian corrected "I don't have 3 64GB systems, they might be 8GB." Someone recorded a *target* config, not what's physically installed. NEVER quote `spec_json->>'ram'` as fact — treat it as unverified, and confirm against the physical box (`free -h` / `dmidecode`) or ask Brian before stating a RAM count. Same staleness risk applies to `spec_json->>'disk'`.

## Procurement Presentation — ORDERABLE OPTIONS ONLY (READ FIRST)

When Brian asks "show me options" / "what's the lowest" / "what can I buy", present **only things he can actually order right now**, and lead with the one that works. He explicitly corrected this (Sep 12 2026): *"you have to give me usable options, not shit you know won't work."*

- **Exclude from the table anything that is not orderable** — EU-only shipping that won't take a US order, China-sail AliExpress (unless a US-warehouse filter is confirmed), hallucinated/unverified SKUs, and bare ITX boards when he wants turnkey. A "museum tour" of dead options is worse than a short honest list.
- **Confirm orderability in the CART, not the marketing copy.** The AOOSTAR R7 page said "German/US warehouse" but the site would not place the order — EU-only. Marketing copy lies; the cart is ground truth. State shipping origin as a first-class fact, not a footnote.
- **Give the hard floor for the spec, then stop.** For dual 2.5GbE + 2x NVMe + 5825U + 64GB, the verified floor is $289 (EU-locked) / $353.83 (AliExpress China sail) / $359 (Amazon US turnkey). There is no $250 US-stocked box with that spec — say so plainly instead of padding the list with fails.
- **Respect the hard budget cap.** If he says "under $300", don't keep circling back to a $359 box — answer the under-$300 question directly, even when the honest answer is "the spec doesn't exist under $300; your only clean US option is X."

## X79 Board Specifications (VERIFIED Sep 19 2026 — HARD FACT)
- Brian's 4 X79 Chinese ATX boards: **4 DIMM slots per board, 64GB max (4x16GB DDR3 ECC)**.
  NOT 8 DIMM, NOT 128GB. This was corrected by Brian directly — hard fact, long expiry.
- Supermicro X9DR3-F boards (Nodes 5-8 in rack): 8 DIMM slots, up to 256GB.
  DIFFERENT hardware — do not mix specs between Chinese ATX and X9DR3-F boards.
- These are the 2026 corrected specs — future sessions should NOT revert to 128GB assumption.
