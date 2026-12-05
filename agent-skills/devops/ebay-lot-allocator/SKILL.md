---
name: ebay-lot-allocator
description: "Parse any eBay order paste — CPUs, RAM, boards, PSUs, GPUs, anything — allocate to infrastructure vs playground"
version: 2.0.0
tags: [procurement, hardware, dealsdesk, allocation]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# eBay Lot Allocator

## When to Use
Brian pastes an eBay order confirmation for ANY hardware. Parse it, decide what to keep for ecosystem infrastructure builds, release the rest to playground for DealsDesk + Brian to flip or repurpose.

## Workflow (Same for CPUs, RAM, boards, GPUs, PSUs, chassis, anything)

### Step 1: Parse the Paste
Extract from the eBay order:
- Seller name + location (real recycler? individual?)
- Item title + full description (gems hide in description, not title)
- Total price (with tax/shipping)
- Individual items, models, quantities
- Order number and date

### Step 2: Identify What's Useful for Infrastructure
Cross-reference against current ecosystem needs:

**ALWAYS KEEP (critical infrastructure):**
- Coffee Lake i3/i5/i7 (DDR4, UHD 630 for Waydroid/Playwright)
- Any K-series unlocked chip
- 32GB+ DDR4 RDIMM sticks (Rome build)
- 16GB+ DDR4 SODIMM sticks (mini PC builds)
- H11DSi boards or any SP3 dual-socket
- Server chassis with 4+ PCIe slots and fan walls
- 1200W+ server PSUs (tested working)
- MI50, V100, or any 32GB+ GPU
- 10GbE SFP+ cards

**KEEP IF NEEDED (worker infrastructure):**
- Haswell i3/i5 (HD 4400+ for light workers)
- LGA 1150/1151/1151v2 boards at $30-60
- 8-16GB DDR3 ECC sticks
- Any DDR4 stick 8GB+
- 256GB+ SSDs
- 500-1000W PSUs
- 1-4GbE NICs

**PLAYGROUND (flip or repurpose):**
- DDR2 or older RAM
- LGA 775/1366 era boards
- Core 2 Duo/Quad, Pentium 4/D
- Under 128GB storage
- Under 500W PSUs (unless special)
- Any GPU under 8GB VRAM
- Engineering samples, untested, or damaged

### Step 3: Map to Specific Builds
For each kept item, tag which build it serves:

| Build | What It Needs |
|-------|--------------|
| SBOS Server | 8350K-class CPU, Z370/Z390 board, 32GB DDR4, 1TB NVMe |
| Agent Host | 9100/8100-class CPU, H310/B360 board, 16-32GB DDR4, 256GB SSD |
| Rome GPU Node | EPYC 7252, H11DSi, 32GB DDR4-2933 RDIMM, MI50s, 2000W PSU |
| Scraper Node | Haswell i3, H81/B85, 16GB DDR3, 256GB SSD |
| Light Worker | Any Haswell+, any board, 8-16GB RAM, 128GB+ SSD |

### Step 4: Output the Allocation
```
EBAY LOT: [title] — $[price] from [seller] — [date]

INFRASTRUCTURE — [N] items to keep:
  [item] ×[qty] → [build] ([purpose])
  ...

PLAYGROUND — [N] items for Brian + DealsDesk:
  [item] ×[qty] — flip @ ~$[each] or repurpose
  ...

SURPLUS RECOVERY: ~$[total]
ECOSYSTEM VALUE: [what this lot enables]
```

### Step 5: Bridge to DealsDesk
Send allocation to `altair.knowledge_bridge` with target='dealsdesk'. She records in `surplus_pipeline` (kept) and `surplus_recovery` (playground).

### Step 6: Update Procurement Docs
If this lot reveals new patterns (new seller, new price floor, new hardware category), update:
- `/home/dealsdesk/knowledge/real-procurement-path.md`
- `/home/dealsdesk/knowledge/cpu-lot-hunting-training.md` (or create new training for new category)

## Classification Rules

1. **Does it fill an active build gap?** → Keep. Highest priority.
2. **Is it DDR4 or newer generation?** → Strong preference to keep.
3. **Is it a known ecosystem multiplier?** (GPU, SP3 board, server chassis) → Keep.
4. **Is it cheap worker material?** (Haswell/DDR3) → Keep if pool < target.
5. **Would we buy this individually at this price?** → If no, playground.
6. **Is it broken, untested, or ancient?** → Playground or trash.

## Pitfalls

- **Check the full description.** Gems hide outside the title (8350K wasn't in the iGreen title).
- **Count matches listing.** If title says 26 and description lists 23, flag it.
- **ES/QS engineering samples may not boot in retail boards.** Always playground.
- **"Untested" from individuals = tested and failed.** Recyclers with 99%+ feedback are different.
- **Don't allocate until items arrive.** Status = 'allocated', not 'building'.
- **This skill handles ANY hardware type.** Don't get stuck in CPU-only thinking.
