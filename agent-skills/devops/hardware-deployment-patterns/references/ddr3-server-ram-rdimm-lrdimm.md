# DDR3 Server RAM — RDIMM vs LRDIMM & the DL380p Fallback

**Source:** Sep 10, 2026 session (32GB DDR3 sourcing for the Chinese X79 boards).

Companion to `references/huananzhi-x79-dual-oem-boards.md` (the Chinese 4-slot boards
themselves: model, slots, 8Rx4 rank requirement, part numbers, pricing, RFQ).

## The fallback that de-risks the 32GB RDIMM purchase

The four Chinese 4-slot X79 boards may or may not POST 32GB DDR3 RDIMM — their BIOS
is unverified for registered + high-rank memory. The same sticks have a guaranteed home:

- **DL380p Gen8** (both owned: dl380-1, dl380-2) runs **E5-2670 v2** — same Ivy
  Bridge-EP generation as the X79 fleet's E5-2650 v2 — and **natively supports
  registered DDR3 RDIMM** (and LRDIMM). No BIOS gamble.
- Both sit at 128GB = 16×8GB, leaving **8 free DIMM slots each** (24 slots total,
  12 per CPU).
- 4×32GB = 128GB drops into one server's free slots (128GB → 256GB) or splits 2+2
  across both.

**Takeaway:** buying 32GB RDIMM is never dead stock — Chinese boards first, DL380p
as the guaranteed fallback.

## LRDIMM vs RDIMM — why LRDIMM is a trap on Chinese boards

- **LRDIMM (load-reduced)** has an isolation memory buffer (iMB) the BIOS must
  initialize over SMBus at POST. Only server firmware (Supermicro/Dell/HP E5 boards)
  does this — and even those needed BIOS updates. Chinese X79 boards (hacked consumer
  BIOS) will NOT POST LRDIMM even though E5 v2 supports it at the CPU level.
- **RDIMM (registered)** is the correct type. 32GB DDR3 RDIMM is high-rank; the
  huananzhi reference specifies **8Rx4** for those boards (8 ranks = the E5-2650 v2
  per-channel limit, so only 1 DIMM/channel). Whether a given Chinese board POSTs
  registered + high-rank at all is only settled by POSTing one stick.
- On a 4-slot board (1 DIMM/channel) LRDIMM gives zero benefit anyway — its point is
  3-DIMMs-per-channel density.

## DL380p Gen8 max memory math — why 24×32GB = 768GB needs LRDIMM

- 24 slots = 12 per CPU = 4 channels × 3 slots per channel.
- E5-2600 v2 caps ~8 ranks per channel. High-rank 32GB RDIMM (4Rx4 or 8Rx4) blows
  that budget at 3 DIMMs/channel, so **RDIMM cannot fill all 24 slots**.
- **768GB (24×32GB) requires LRDIMM** (presents as 2 ranks regardless of physical
  rank). Never promise 768GB on RDIMM.

## HP SmartMemory (DL380p Gen8 gotcha)

- Non-HP sticks POST fine but throw an **F1-to-continue prompt** at boot and run fans
  higher.
- Suppress: RBSU → Server Availability → POST F1 prompt = Delay/Disable.
- Don't mix RDIMM + LRDIMM in the same server; avoid high-rank + dual-rank in the same
  channel (downclocks to the slowest module).

## Pricing freshness (checked Sep 10, 2026)

`dealsdesk.price_reference` holds 32GB DDR3 ECC RDIMM at ~$25–29/stick, but the rows
were fetched **Aug 4 2026 = stale** (the build-planner rule flags >30 days). LRDIMM
~$18 (Aug 11, thin n=4). Re-run the eBay sold sweep before quoting or buying. Watch
kit-vs-stick contamination: a "4x8GB kit" row sits beside single-stick prices and
pollutes any naive average.
