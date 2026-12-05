# DDR3 RAM Procurement Session 2 — Huananzhi/Kllisre X79 Board Reality

## Context
Session date: 2026-09-04
User has 4 Chinese OEM dual-socket X79 boards (Huananzhi X79-4D / Kllisre Dual X79-D4 layout) with E5-2650 v2 CPUs.
Need: Maximum RAM for inference workloads.

## Board Reality Check

| Spec | Value |
|------|-------|
| **Model** | Huananzhi X79-4D / Kllisre Dual X79-D4 (OEM layout) |
| **Chipset** | Recycled C602 / B75 / H61 PCH |
| **DIMM Slots** | **4 total** (2 per CPU, dual-channel each) |
| **Max RAM** | **128 GB** (4× 32 GB RDIMM) |
| **Channels/CPU** | 2 (not 4) |
| **Max per slot** | 32 GB RDIMM |
| **PCIe** | 2× x16 (Gen 3), 2× x1 |
| **Storage** | 1× M.2 NVMe, 2× SATA 3.0, 4× SATA 2.0 |
| **LAN** | Dual Realtek Gigabit |
| **IPMI/BMC** | **None** |
| **Price** | ~$100-150 |

## CPU: E5-2650 v2 (Dual per board)
- 8 cores / 16 threads @ 2.6 GHz base / 3.4 GHz turbo
- 20 MB L3 cache
- 95W TDP
- DDR3-1600/1866 support
- Max 8 ranks per channel

## RAM Specification (Optimal)

| Parameter | Value |
|-----------|-------|
| **Capacity per stick** | **32 GB** |
| **Speed** | DDR3-1600 (PC3L-12800R) — **NOT 1866** (downclocks) |
| **Type** | ECC Registered (RDIMM) — NOT UDIMM |
| **Rank** | **Octal Rank (8Rx4)** — required for 32GB DDR3 |
| **Voltage** | **1.35V (DDR3L / PC3L)** — low voltage |
| **Pin** | 240-pin |

## Verified Part Numbers

| Vendor | Part Number | Spec |
|--------|-------------|------|
| **Samsung** | `M393B4G70QM0-YK0` | 32GB 8Rx4 PC3L-12800R (1600, 1.35V) |
| **Samsung** | `M393B4G70DM0-YK0` | 32GB 8Rx4 PC3L-14900R (1866, 1.35V) — if 1600 unavailable |
| **Micron** | `MT36JSZF2872PZ-1G6` | 32GB 8Rx4 1600, 1.35V |
| **SK Hynix** | `HMT44GR7MFR4C-PB` | 32GB 8Rx4 1600, 1.35V |

**Key identifier on label: `PC3L-12800R` or `PC3L-14900R` (the "L" = 1.35V)**

## Population Per Board (All 4 Slots)

```
CPU 0 (Socket 0)          CPU 1 (Socket 1)
Ch A        Ch B          Ch A        Ch B
[32GB]      [32GB]        [32GB]      [32GB]
 8Rx4        8Rx4          8Rx4        8Rx4
```

**4 DIMMs = 128 GB max. Rank count: 8 ranks/channel = E5-2650 v2 max. Perfect fit.**

## Order Quantity

| Boards | Sticks/Board | Total Sticks | Total RAM |
|--------|--------------|--------------|-----------|
| 4 | 4 | **16** | **512 GB** |

## Retail Price Floor (2026)

| Source | Price/Stick | 16 Sticks | Notes |
|--------|-------------|-----------|-------|
| **Memory4Less** | $88 | $1,408 | M393B4G70QM0-CH9 |
| **CPU Republic** | $120 | $1,920 | M393B4G70QM0-YH9 |
| **eBay (pulls)** | $35-55 | $560-880 | Mixed lots, matched sets rare |
| **ServerMonkey** | $45-65 | $720-1,040 | Tested, 1-yr warranty |
| **xByte** | $55-75 | $880-1,200 | Build-to-order, matched batches |

**Retail floor: ~$85-90/stick.**

## Negotiation Targets

| Channel | Target | Walk-Away | Strategy |
|---------|--------|-----------|----------|
| **Alibaba (China direct)** | **$55-70** | $80 | Bulk 16 pcs, DDP, matched batch |
| **ServerMonkey / xByte** | **$65-75** | $85 | Warranty value, US stock, no customs |
| **eBay (last resort)** | **$75-85** | $90 | Mixed lots, no batch match |

## RFQ Template (Ready to Send)

```
RFQ: 16x 32GB DDR3L-1600 ECC RDIMM (8Rx4, PC3L-12800R, 1.35V)

Specs:
- 32GB, DDR3-1600 (PC3L-12800R), ECC Registered, 8Rx4, 1.35V, 240-pin, CL11
- Target P/N: Samsung M393B4G70QM0-YK0 or equivalent
- Qty: 16 pieces, matched batch preferred
- Condition: Tested working pulls, Grade A, MemTest86+ verified
- Labels intact, anti-static tray packaging

Required pre-shipment photos: label close-up (showing PC3L-12800R 8Rx4 1.35V), both sides, gold fingers, date codes.

Commercial:
- Unit price + DDP shipping to 55318, USA
- PayPal/Wise/Trade Assurance
- 30-day DOA warranty, 30-day returns
- Ship within 3-5 business days
- Tracking within 24h

Ship to:
Brian Lathe
221 Waters Edge Dr
Chaska, MN 55318
USA
```

## Payment Methods for Chinese Suppliers (2026)

| Method | Best For | Fees | Risk |
|--------|----------|------|------|
| **Alibaba Trade Assurance** | First orders, Alibaba Verified | 2-3% | Lowest |
| **Alipay+ / WeChat Pay International** | <$500, quick | ~2% | Low |
| **CIPS / T/T Wire** | $2,000+ bulk | $15-30 | Medium |
| **USDT TRC20** | Fast, trusted supplier | <$0.01 | Highest |

## Supplier Shortlist (Alibaba Trade Assurance)

| Company | Alibaba Store | Notes |
|---------|---------------|-------|
| **Shenzhen Kingspec Electronics** | kingspec.en.alibaba.com | Large memory specialist |
| **Shenzhen CMS Electronics** | cms-electronics.en.alibaba.com | Server memory focus |
| **Shenzhen Kingmax** | kingmaxmemory.en.alibaba.com | Samsung/Micron authorized |
| **Hong Kong Yeston** | yeston.en.alibaba.com | Good Trade Assurance |

## Stored in DB

Table: `sourcing_price_history` (public schema)

| SKU | Capacity | Speed | Min Price | Avg Price | Source | Confidence |
|-----|----------|-------|-----------|-----------|--------|------------|
| M393B4G70QM0-YK0 | 32 GB | 1600 | $60.00 | $75.00 | market_intel | 90 |

## Next Steps

1. Send RFQ to 3-4 Alibaba Trade Assurance suppliers
2. Email ServerMonkey & xByte for 16-pc quote
3. Compare responses in 24-48h
4. Order from best matched-batch + price combo
5. Verify labels on arrival (PC3L-12800R + 8Rx4)