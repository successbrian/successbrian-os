# Huananzhi X79-4D / Kllisre Dual X79-D4 OEM Boards

**Session:** Aug 30, 2026 — Brian purchased 4 boards, identified via photo analysis

---

## Board Identification

| Attribute | Value |
|-----------|-------|
| **Model** | Huananzhi X79-4D / Kllisre Dual X79-D4 (same OEM layout) |
| **Category** | Generic Chinese OEM dual-socket X79 |
| **Form Factor** | E-ATX (~281mm × 255mm) |
| **Sockets** | Dual LGA 2011-0 (Square ILM) |
| **Chipset** | Recycled Intel C602 / B75 / H61 PCH |
| **CPUs Supported** | E5-2600 v1 (Sandy Bridge-EP), E5-2600 v2 (Ivy Bridge-EP) |
| **Exclusions** | No v3/v4 (LGA 2011-v3), no Core i7 consumer CPUs |

---

## Memory Architecture (CRITICAL — Differs from Standard C600)

| Spec | Value |
|------|-------|
| **Total DIMM Slots** | **4** (not 8) |
| **Slots per CPU** | **2** (not 4) |
| **Channels per CPU** | **2** (dual-channel, not quad-channel) |
| **Max Capacity** | **128 GB** (4× 32 GB RDIMM) |
| **Max per Slot** | 32 GB RDIMM |
| **Supported Types** | DDR3 ECC RDIMM, DDR3 non-ECC UDIMM |

---

## Population Rules

```
CPU 0 (Socket 0)          CPU 1 (Socket 1)
Ch A        Ch B          Ch A        Ch B
[DIMM]      [DIMM]        [DIMM]      [DIMM]
```

**Only 4 DIMMs total = 128 GB max per board. Cannot expand further.**

---

## CPU + RAM Compatibility (E5-2650 v2)

| DIMM Capacity | Rank Config | Ranks/Channel | Max DIMMs/CPU | Total Capacity |
|---------------|-------------|---------------|---------------|----------------|
| 8 GB | 2Rx4 (dual) | 2 | 2 | 32 GB |
| 16 GB | 4Rx4 (quad) | 4 | 2 | 64 GB |
| **32 GB** | **8Rx4 (octal)** | **8 (MAX)** | **1** | **64 GB per CPU = 128 GB total** |

**32 GB DIMMs (8Rx4) = 8 ranks/channel = E5-2650 v2 limit. Only 1 DIMM per channel allowed.**

---

## DDR3L Support

| Voltage | Supported? | Notes |
|---------|------------|-------|
| **1.35V (DDR3L)** | ✅ **Yes** | Preferred — cooler, lower power |
| 1.5V (Standard DDR3) | ✅ Yes | Works, runs hotter |

**Search term:** `"32GB DDR3L ECC RDIMM 1600 8Rx4"` or Samsung `M393B4G70QM0-YK0`

---

## Expansion & Storage

| Interface | Count | Spec |
|-----------|-------|------|
| PCIe 3.0 x16 | 2 | Full-length (orange slots) |
| PCIe x1 | 2 | |
| M.2 NVMe | 1 | PCIe 3.0 x4 (2242/2260/2280) |
| SATA 3.0 | 2 | 6 Gbps (orange) |
| SATA 2.0 | 4 | 3 Gbps (black) |

---

## Power & I/O

| Connector | Count |
|-----------|-------|
| 24-pin ATX | 1 |
| 8-pin EPS 12V | 2 (one per CPU) |
| VRM | 7+7 phase, dual heatsinks |
| POST Code Display | 2-digit LED |
| LAN | Dual Realtek Gigabit |
| USB | 3.0 + 2.0 rear + internal headers |
| Audio | Realtek 5.1 channel |

---

## For 4 Boards (Brian's Purchase)

| Target | Total RAM | DIMMs Needed | Est. Cost |
|--------|-----------|--------------|-----------|
| **Max out (128 GB each)** | **512 GB** | **16 × 32 GB** | **~$880-1,200** (updated) |
| 64 GB each | 256 GB | 16 × 16 GB | ~$320-480 |
| 32 GB each | 128 GB | 16 × 8 GB | ~$160-240 |

---

## 32GB DDR3-1600 ECC RDIMM Spec (8Rx4 DDR3L)

| Parameter | Requirement |
|-----------|-------------|
| Capacity | 32 GB |
| Speed | DDR3-1600 (PC3L-12800R) — **NOT 1866, downclocks to 1600** |
| Type | ECC Registered (RDIMM) — NOT UDIMM, NOT LRDIMM |
| Rank | **Octal Rank (8Rx4)** — critical for 32GB density |
| Voltage | **1.35V (DDR3L / PC3L)** — low voltage mandatory |
| Pin | 240-pin |
| CAS | CL11 |

**Target Part Numbers:**
- Samsung: `M393B4G70QM0-YK0` (PC3L-12800R, 8Rx4, 1.35V)
- Samsung: `M393B4G70DM0-YK0` (PC3L-14900R, 8Rx4, 1.35V) — if 1600 unavailable
- Micron: `MT36JSZF2872PZ-1G6`
- SK Hynix: `HMT44GR7MFR4C-PB`

**Key Identifier:** `PC3L-12800R` or `PC3L-14900R` (the "L" = 1.35V DDR3L)

---

## Live Retail Pricing (Aug 2026)

| Source | Variant | Price/Stick | Notes |
|--------|---------|-------------|-------|
| **Memory4Less** | M393B4G70QM0-CH9 | **$88** | In stock, specialty retailer |
| **CPU Republic** | M393B4G70QM0-YH9 | **$120** | Higher margin, low volume |
| **Retail Floor** | — | **~$85-90** | Validated baseline |

---

## Wholesale Negotiation Targets

| Channel | Target | Walk-Away | Strategy |
|---------|--------|-----------|----------|
| **Alibaba (China direct)** | **$55-70** | $80 | Bulk 16 pcs, DDP, matched batch |
| **ServerMonkey / xByte** | **$65-75** | $85 | Warranty value, US stock, no customs |
| **eBay (last resort)** | **$75-85** | $90 | Mixed lots, no batch match |

**Total Budget (16 sticks for 4 boards):**
- Best (Alibaba $60): $960
- Target (Alibaba $70 / US $75): $1,120-1,200
- Walk-away (Alibaba $80 / US $85): $1,280-1,360

---

## RFQ Template for Chinese Suppliers

**Critical Requirements:**
- 16 pieces, matched batch (same date code / batch)
- Tested working pulls, Grade A, MemTest86+ verified
- Labels intact: PC3L-12800R, 8Rx4, 1.35V visible
- Anti-static tray packaging
- Pre-shipment photos: label close-up, both sides, gold fingers, date codes

**Commercial Terms:**
- DDP to 55318 (Chaska, MN, USA)
- Alibaba Trade Assurance / USDT TRC20 / CIPS wire
- 30-day DOA replacement, 30-day returns
- Ship within 3-5 business days
- Tracking within 24h

---

## Chinese Supplier Payment Methods (2026)

| Method | Status 2026 | Notes |
|--------|-------------|-------|
| **Alipay International / Alipay+** | **Dominant** | Cross-border via AlipayHK, KakaoPay, GCash, Touch 'n Go |
| **WeChat Pay International** | **Dominant** | Bound to overseas cards via WeChat Wallet |
| **UnionPay International (UPI)** | **Standard** | Direct debit/credit via UnionPay network |
| **CIPS (Cross-Border Interbank Payment System)** | **Growing** | RMB settlement, bypassing SWIFT — for T/T wires |
| **USDT/USDC (TRC20, Arbitrum, Optimism)** | **Ubiquitous for B2B** | Stablecoin settlement standard for SME trade |
| **Alibaba Trade Assurance** | **Still standard** | Now integrated with Alipay+ / UnionPay |
| **Western Union / MoneyGram** | **Declining** | High fees, compliance friction |

**For US Buyer (No PayPal/Wise):**
1. **Alibaba Trade Assurance** → pay with US debit/credit/ACH to Alibaba's US entity
2. **USDT/USDC on Tron/Arbitrum** → direct to supplier wallet
3. **CIPS wire** → ask for supplier's CIPS participant code

---

## Database Tracking

**Table:** `public.sourcing_price_history`

```sql
INSERT INTO sourcing_price_history (
    sku, product_type, form_factor, capacity_gb, speed_mhz,
    min_price, avg_price, last_checked, source_url,
    specs_json, confidence_score, source_type
) VALUES (...);
```

**Key Fields:**
- `sku` — UNIQUE, upserted (e.g., `M393B4G70QM0-YK0`)
- `product_type` — 'RAM'
- `form_factor` — 'RDIMM'
- `capacity_gb` — 32
- `speed_mhz` — 1600
- `min_price`, `avg_price` — numeric
- `specs_json` — rank, voltage, DDR3L flag, manufacturer, variant, source attribution
- `confidence_score` — 0-100
- `source_type` — 'retail_specialty', 'market_intel', 'supplier_quote'

**Example Records Stored:**
- `M393B4G70QM0-CH9` — $88 retail (Memory4Less)
- `M393B4G70QM0-YH9` — $120 retail (CPU Republic)
- `M393B4G70QM0-YK0` — $60-75 target wholesale (market intel)

---

## Procurement Workflow

1. **Send RFQ to 3-5 Alibaba suppliers** with $60-70 target, DDP 55318
2. **Email ServerMonkey & xByte** for 16-pc quote (reference retail $88-120)
3. **Compare responses in 24-48h** — prioritize matched batch + price
4. **Order from best combo** → track in `sourcing_price_history` as 'supplier_quote'
5. **On receipt:** MemTest86+ 4 passes → deploy to boards

---

## Key Differences vs Standard C600 Server Boards

| Feature | Standard C600 (Supermicro X9DRi, etc.) | Huananzhi/Kllisre OEM |
|---------|----------------------------------------|----------------------|
| DIMM Slots | 8 (4 per CPU) | **4 (2 per CPU)** |
| Channels/CPU | 4 (quad-channel) | **2 (dual-channel)** |
| Max RAM | 512 GB+ (8× 64GB LRDIMM) | **128 GB (4× 32GB RDIMM)** |
| Bandwidth | 4-channel | **2-channel (50%)** |
| PCH | Native C602/604/606/608 | **Recycled C602/B75/H61** |
| Cost | $200-500 used | ~$96 all-in (imported) |

---

## Pitfalls Documented

1. **Cannot use 8× 16 GB or 8× 8 GB** — only 4 slots exist
2. **128 GB is hard ceiling** — no workaround, no BIOS option, no slot expansion
3. **32 GB DIMMs must be 8Rx4** — quad-rank 16GB works but caps at 64 GB/board
4. **DDR3L preferred** — 1.35V runs cooler on budget VRM
5. **No ECC UDIMM > 16 GB** — 32 GB UDIMMs don't exist for DDR3
6. **These are budget boards** — not enterprise grade, no IPMI, limited validation

---

## Procurement Checklist for 4 Boards at 128 GB Each

- [ ] **16 × 32 GB DDR3-1600 ECC RDIMM (8Rx4, DDR3L 1.35V)**
- [ ] Part number: Samsung `M393B4G70QM0-YK0` or equivalent Micron/SK Hynix
- [ ] Matched sets: 4-stick kits × 4 boards
- [ ] Tested working pulls (not "untested")
- [ ] 30-day return minimum
- [ ] Target: ~$55-75/stick = ~$880-1,200 total

---

## Related Skills

- `hardware-deployment-patterns` — main umbrella skill
- `infrastructure-planning` — procurement workflow
- `dealsdesk-pricing-workflow` — pricing verification
- `procurement-pipeline` — RFQ template, sourcing_price_history tracking, Chinese supplier payment methods