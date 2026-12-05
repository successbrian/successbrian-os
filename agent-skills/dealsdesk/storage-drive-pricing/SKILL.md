---
name: storage-drive-pricing
description: Classify and price storage drives by form factor.
category: dealsdesk
tags: [storage, ssd, hdd, nvme, pricing, dealsdesk, form-factor, sff, lff]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Storage Drive Classification & Pricing

## Trigger
Use when pricing, grading, or classifying storage drives (SSD / NVMe / HDD) — in the
DealsDesk audit, any hardware-flip pipeline, or when answering "what drives does this
server need / what's a good price."

## Core principle
Price is set by **form factor + interface + capacity**, NOT capacity alone. These are
four different products at four different prices:
- 4TB 2.5" SATA SSD ~$275
- 4TB M.2 NVMe ~$400
- 4TB U.2 NVMe ~$250
- 4TB 3.5" HDD ~$40

The old flat keys (`4tbssd` / `4tbnvme` / `4tbhdd`) collapsed 2.5" SATA into M.2 NVMe and
produced false deal signals — a $268 Samsung 870 EVO 4TB looked like "58% off" against a
$650 bucket MV when its real value is ~$275 (market price, not a deal).

## Canonical form-factor keys
Format `{form_factor}-{capacity}` — e.g. `sata25-4tb`, `u2nvme-3.84tb`, `hdd35-18tb`.

| key | meaning |
|-----|---------|
| sata25 | 2.5" SATA SSD (consumer 870 EVO/QVO/MX500/BX500 + enterprise SATA) |
| sas25  | 2.5" SAS SSD (enterprise, e.g. PM1643) |
| m2nvme | M.2 NVMe (2280/2230/2242/22110) |
| m2sata | M.2 SATA SSD (rare) |
| u2nvme | U.2/U.3 NVMe (enterprise 2.5") |
| msata  | mSATA |
| hdd25  | 2.5" HDD (laptop) |
| hdd35  | 3.5" HDD (desktop/NAS/enterprise) |

## Classification decision tree (priority order)
1. `u.2` / `u2` / `u.3` / `u3` → u2nvme
2. `msata` / `m-sata` → msata
3. `m.2` / `m2` / `2280` / `2230` / `2242` / `22110` → m2sata (if sata AND not nvme) else m2nvme
4. `sas` → sas25 (if ssd AND not hdd) else hdd35 (SAS HDD)
5. `nvme` → m2nvme
6. `sata` → hdd25/hdd35 (if hdd) else sata25
7. `ssd` / `solid state` → sata25
8. `hdd` / `hard drive` → hdd25 (if 2.5") else hdd35

Pitfalls (all bit us live):
- **"SATA" alone does not mean HDD.** "SATA SSD", "870 EVO", "QVO" are SSDs. SSD indicators
  (ssd / evo / qvo / pro / pm9 / p4510 / p4610 / sn850 / optane ...) take precedence over
  bare `sata`/`sas`. A "Samsung 870 EVO 4TB SATA" was mis-keyed `4tbhdd` ($70) instead of `sata25-4tb` ($275).
- Skip a capacity token if near `ddr`/`ram`/`memory`/`dimm`/`ecc` — that's RAM, not storage.
  ("16GB RAM + 1TB SSD" must yield only the 1TB storage key.)
- Fractional TB (3.84 / 7.68 / 15.36) keep the decimal in the key (`u2nvme-3.84tb`); do NOT
  strip it into "384tb". Enterprise drives are 3.84/7.68/15.36, not 4/8/16.
- `mobile` in a GPU title = laptop GPU chip, no desktop reference applies (RTX A2000 Mobile ≠ A2000 desktop).

## Source-tier weighting for market value
Not all price sources are equal. Reject active-listing ("asking") prices:
- **tier 1 (sold)** — source contains "sold" or "completed" → market value. Gold standard.
- **tier 2 (estimate)** — Gemini Pro, Core 4 Solutions, supplier_inventory, sourcing_price_history → usable fallback.
- **tier 3 (active/asking)** — "eBay Browse API" (without "sold"), "BIN", "live", "ask", "hierarchy estimate" → INFLATED, reject.

Use tier-1 median if any exists; else tier-2; never tier-3.
Classic bug: `price_snapshot_log` source "eBay Browse API" is **active-listing** data, not sold —
"RTX 4060 Ti" = $724 active vs $380 sold/completed; "DDR5 32GB" = $425 active vs ~$150 real.
Tiering dropped these inflated references.

## Target-price table
Storage uses a curated `storage_target_prices` table (form_factor, capacity, market_value,
source, note) rather than the noisy sold-data pipeline alone. Curated values override the
auto-sold storage refs. Built by `build_storage_target_prices.py` (44 rows, idempotent —
safe to re-run). Each row tagged `ebay_sold` / `supplier_sold` / `market_estimate` for provenance.

## Server drive compatibility (what fits where)
- 2.5" SFF hot-swap: SAS or SATA (6Gbps on Gen8, 12Gbps on Gen9+).
- 3.5" LFF: 3.5" drives only.
- **18TB+ HDDs are 3.5" LFF ONLY.** 2.5" HDDs max out ~5TB (Seagate Barracuda 5TB, 15mm).
- HP ProLiant Gen8 requires HP SmartDrive Gen8 caddies — bare drives won't seat in hot-swap bays.
- Gen8 backplane is SAS-2 (6Gbps); **no NVMe U.2** (that's Gen9+).
- Database servers (Postgres) need SSD for random I/O. An 18TB 7200RPM HDD is
  sequential/archival — wrong tool for a DB, regardless of whether it physically fits.

## Implementation (DealsDesk)
- `/home/dealsdesk/scripts/whole_database_audit.py` — `_storage_ff()`, `storage_keys()`, `build_reference_index()`.
- `/home/dealsdesk/scripts/build_storage_target_prices.py` — seeds `storage_target_prices`.
- `/home/dealsdesk/scripts/verify_audit.py` — regression check (19 checks). Run: `sudo -u postgres python3 verify_audit.py`.

## Price-comparison discipline for new retail drives

When the user asks whether a candidate has **better brand-new pricing**, compare the exact same capacity, interface, form factor, and condition. Record the quote date, seller, price, shipping, warranty, and stock state; do not treat a search-result snippet or a marketplace asking price as a verified market value.

- Prefer current first-party/authorized-retailer listings for a new-drive price, then corroborate with completed/sold evidence when available.
- Compare architecture, not just price: TLC vs QLC, DRAM cache vs DRAM-less, endurance/TBW, warranty, and sustained-write behavior. A cheaper QLC/DRAM-less drive is not automatically a better value for a workstation or production use.
- If the candidate is not the cheapest, say so only after checking comparable candidates; otherwise report "not verified" and identify the missing evidence instead of inventing market tiers or inflation claims.
- Keep asking prices separate from market value. Label them `active listing`, and never use them alone to declare a deal.

## References
- `references/seed-prices.md` — the 44-row target-price table + the specific bug cases fixed.
- `references/nvme-2tb-2026-09-13.md` — Orico O7000 comparison and the evidence/verification lessons from the 2TB Gen4 pricing review.
