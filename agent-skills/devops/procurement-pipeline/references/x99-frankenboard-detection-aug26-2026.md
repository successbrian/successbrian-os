# Chinese X99 Frankenboard Detection (AliExpress/eBay — Aug 26, 2026)

When evaluating cheap dual/single-socket "X99" board+CPU combos (typically $50–$240 on AliExpress/eBay), watch for **recycled-chipset frankenboards**: the seller desolders an old LGA 1150 (Haswell) board's socket, drops an LGA 2011-3 socket on top, and relabels it "X99". They POST, but they are NOT a real X99 platform.

## The #1 tell — chipset contradicts the socket

Real X99/C612 boards say `Chipset: C612` (or X99). A frankenboard lists a **B85 / Q87 / C226 / H81 chipset** — these are LGA 1150 Haswell chipsets. If you see `Socket: LGA 2011-3` + `Chipset: B85/Q87/C226`, it's a recycled board. **Disqualifying, regardless of price.**

Seen live: MACHINIST X99 RS9 @ $64.71 (listing "Chipset: B85/Q87/C226"). Also see the "dropdown-bait" DL360 Gen10 scam pattern in the main SKILL.md (same family of deception).

## Secondary tells

- **"Four-channel DDR4" claim on a B85/Q87/C226 chipset** is physically impossible — those chipsets are dual-channel DDR3. A board claiming quad-channel DDR4 + recycled chipset is lying about the memory spec too.
- **CPU model left as socket language, not a model** — "2× Intel LGA 2011-3 V3V4 series CPU" means "CPU unspecified". A real listing names the CPU (E5-2680 v4, E5-2699 v3). No model = assume the cheapest 8C/16T part (E5-2620 v4).
- **Unbranded / "Unbranded" board brand** — no BIOS updates, no support, no QVL. Relatively-reputable AliExpress brands: HUANANZHI, JINGSHA, KILISRE. Still verify chipset on those too — they ship both genuine and recycled boards.

## AliExpress dropdown-bait scam (sold-out RAM variant)

The headline photo/title shows the RICHEST variant (2× top CPU + 64GB RAM + SSD), but the price shown is the CHEAPEST variant. The RAM/SSD is a dropdown option that is **"sold out"** (or never existed in quantity). Spot it fast:

1. Headline price = board-only or board + 1 low-end CPU.
2. Title/photo = board + 2× top CPU + RAM + SSD.
3. Default-selected dropdown = a middle option.
4. RAM/SSD variant = "sold out" or priced so high you'd never pick it.

The seller's goal is to get the listing into your comparison set with a deceptive headline, then upsell. **Always resolve the actual dropdown price for the variant you'd actually buy, and factor RAM/SSD as a separate $60–80 sourcing cost when the variant is sold out.**

## v3 vs v4 CPU distinction (don't conflate)

| | E5-2699 v3 | E5-2695 v4 |
|---|---|---|
| Cores/threads (×2) | 18C/36T ×2 = 36C/72T | 18C/36T ×2 = 36C/72T |
| TDP (each) | **145W (290W total)** | 120W (240W total) |
| Process | Haswell 22nm (2014) | Broadwell 14nm (2016) |
| Native RAM | DDR4-2133 | DDR4-2400 |

v3 = Haswell (22nm, 2014); v4 = Broadwell (14nm, 2016). Same core count, but v3 burns ~50W more and is less efficient per watt. v4 is the better buy when the price is comparable.

## Fair-market reference bands (Aug 2026, used)

- 2× E5-2680 v4 (14C/28T each): ~$50–70
- 2× E5-2695 v4 (18C/36T each): ~$70–90
- 2× E5-2699 v3 (18C/36T each): ~$80–160
- 64GB DDR4-2400 ECC RDIMM (4×16GB): ~$60–80
- Genuine C612 dual-socket X99 board (no CPU/RAM): ~$90–130

## Networking + form-factor gotchas

- **Realtek RTL8111H = 1GbE only.** Many of these boards (JINGSHA X99 D4 DUAL PRO) ship 2× Realtek RTL8111H — budget consumer 1GbE, NOT 2.5GbE and NOT Intel. Cannot aggregate to keep pace with 2.5GbE/10GbE machines. Fine for a worker node (1GbE is plenty for pull-task/push-result), disqualifying for an orchestrator that must talk to the whole fleet (Node Echo's stated requirement is aggregation to keep up with 2.5/10GbE peers).
- **305×330mm boards are E-ATX, not ATX.** Standard ATX = 305×244mm. These boards are ~86mm deeper and won't fit most consumer ATX cases — you need a server/EEB chassis. Check dimensions before buying.
- **290W (2×145W v3) needs real power + cooling:** 850W+ Gold PSU with dual 8-pin EPS, plus two serious coolers (~$60–80 total). The free heatsink that ships with these combos is a cheap square-ILM tower that won't hold 120W+ sustained. Budget for it or the board throttles.

## Verification questions to fire at sellers

1. "Confirm this is a genuine Intel C612 chipset, not a recycled B85/Q87/H81." (A frankenboard seller cannot honestly claim C612.)
2. "What is the exact CPU model (sSpec number, e.g. SR20J for E5-2680 v4)?" (Forces a model, exposes 'unspecified'.)
3. "Which M.2 slots are NVMe vs SATA, and which share lanes with the PCIe x16 slots?" (X99 can't drive 7× full-speed NVMe — the "7× M.2 NVMe" claims are lane-shared or SATA.)
