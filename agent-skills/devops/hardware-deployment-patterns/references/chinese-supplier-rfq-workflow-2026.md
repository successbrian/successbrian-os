# Chinese Supplier RFQ Workflow & Payment Methods (2026)

## Context
When procuring niche server components (DDR3 ECC RDIMM, specific CPU lots, GPU batches) directly from Chinese suppliers, standard Western payment methods often don't apply. This reference captures the 2026 reality for $500-5,000 orders.

---

## 2026 Payment Methods Chinese Suppliers Actually Accept

| Method | Chinese Name | Status 2026 | How It Works | Fees | Best For |
|--------|--------------|-------------|--------------|------|----------|
| **Alipay International / Alipay+** | 支付宝国际 / Alipay+ | **Dominant** | Cross-border via AlipayHK, KakaoPay, GCash, Touch 'n Go partners | ~1-2% | Alibaba Trade Assurance orders |
| **WeChat Pay International** | 微信支付国际版 | **Dominant** | Bound to overseas cards via WeChat Wallet | ~1-2% | Direct supplier links |
| **UnionPay International (UPI)** | 银联国际 | **Standard** | Direct debit/credit via UnionPay network | ~1-1.5% | Card payments to supplier |
| **CIPS (Cross-Border Interbank Payment System)** | 跨境银行间支付系统 | **Growing** | RMB settlement, bypassing SWIFT — for T/T wires | ~$5-15 | Business bank wires |
| **mBridge / CBDC pilots** | 多边央行数字货币桥 | **Pilot/wholesale** | Multi-CBDC (HK, TH, UAE, CN) — not retail yet | N/A | Future |
| **USDT/USDC (TRC20, Arbitrum, Optimism)** | 泰达币 / USDC | **Ubiquitous for B2B** | Stablecoin settlement standard for SME trade | <$0.01 | Direct supplier wallet, instant |
| **Alibaba Trade Assurance** | 阿里巴巴担保交易 | **Still standard** | Now integrated with Alipay+ / UnionPay | 2-3% | Alibaba platform orders |
| **Western Union / MoneyGram** | 西联汇款 | **Declining** | High fees, compliance friction | 5-10% | Avoid |
| **PayPal** | 贝宝 | **Marginal** | Pulled back from China cross-border | 4-5% + FX | Avoid |

---

## Practical Payment Paths for US Buyer (2026)

| Your Situation | Best Option |
|----------------|-------------|
| **US bank + debit/credit card** | **Alibaba Trade Assurance** → pays via Alipay+/UnionPay to Alibaba's US entity |
| **Have crypto (USDT/USDC)** | **Direct stablecoin to supplier wallet** — instant, <$0.01 fee, 24/7 |
| **Business bank wire** | **CIPS-enabled T/T** — ask for their CIPS participant code (faster/cheaper than SWIFT) |
| **No Alibaba account** | **Supplier sends Alipay+/WeChat Pay payment link** — pay via Apple Pay/Google Pay linked card |

---

## RFQ Template for Server Components

### Required Spec Block (Copy into Alibaba inquiry)

```
RFQ: [QTY]x [CAPACITY] [SPEED] [TYPE] [RANK] [VOLTAGE]

Specs:
- Capacity: [e.g., 32GB per module]
- Speed: [e.g., DDR3-1600 (PC3L-12800R)] — NOT 1866
- Type: ECC Registered (RDIMM) — NOT UDIMM, NOT LRDIMM
- Rank: [e.g., 8Rx4 (octal rank)] — CRITICAL for 32GB DDR3
- Voltage: 1.35V (DDR3L / PC3L) — NOT 1.5V
- Pin: 240-pin
- CAS Latency: CL11 (standard for 1600)

Target Part Numbers:
- Samsung: M393B4G70QM0-YK0 (PC3L-12800R, 8Rx4, 1.35V)
- Micron: MT36JSZF2872PZ-1G6
- SK Hynix: HMT44GR7MFR4C-PB

Qty: [e.g., 16 pieces], matched batch preferred (same date codes)
Condition: Tested working pulls, Grade A, MemTest86+ verified
Labels intact, anti-static tray packaging

Pre-shipment photos required:
1. Label close-up (showing PC3L-12800R 8Rx4 1.35V)
2. Both sides of module
3. Gold finger condition
4. Date codes on all modules

Commercial:
- Unit price + DDP shipping to [ZIP], USA
- Payment: Alibaba Trade Assurance / USDT TRC20 / CIPS wire
- 30-day DOA warranty, 30-day returns
- Ship within 3-5 business days
- Tracking within 24h
```

---

## Supplier Vetting Checklist

| Check | How to Verify |
|-------|---------------|
| **Alibaba Verified Supplier** | Gold Supplier badge + years on platform |
| **Trade Assurance enabled** | "Trade Assurance" badge on storefront |
| **Transaction history** | >50 transactions, >95% positive rate |
| **Product category match** | Specializes in server memory / components |
| **Responsive communication** | Replies within 4-8 hours during CN business hours |
| **Willing to provide photos** | Sends label close-ups, gold finger photos pre-shipment |
| **Accepts Trade Assurance** | Confirms Trade Assurance payment method |
| **Provides CIPS code** | For wire payments, gives CIPS participant code |

---

## Red Flags (Walk Away)

- "We only accept Western Union / MoneyGram" → **scam risk high**
- "Send USDT to this wallet, then we ship" → **no recourse if ghosted**
- "Pay 100% deposit before production" → **standard is 30-50%**
- No Alibaba storefront, only WhatsApp/WeChat → **high risk**
- Refuses to send pre-shipment photos → **hiding defects**
- Can't explain rank/voltage specs → **doesn't know product**

---

## Shipping to US (2026)

| Method | Transit | Cost (16 DIMMs ~2kg) | Customs |
|--------|---------|---------------------|---------|
| **DDP (Delivered Duty Paid)** | 7-12 days | $80-150 | Supplier handles |
| **FOB + your freight forwarder** | 7-12 days | $40-80 | You handle |
| **ePacket / China Post** | 15-30 days | $20-40 | You handle, risk of delay |

**For $500-2,000 orders: DDP via Alibaba logistics is simplest.**

---

## Post-Receipt Validation

```bash
# Test each module (run on target server)
memtest86+ /passes=4 /test=all

# Verify in BIOS
# - All 16 modules detected at 1600 MHz
- Correct capacity per slot (32GB)
- Correct rank (8Rx4)
- Voltage 1.35V
```

---

## Linked Conversation

This workflow was derived from the August 2026 session procuring 16× 32GB DDR3L-1600 ECC RDIMM (8Rx4) for Huananzhi X79-4D dual-socket boards (4 DIMM slots per board, 2 per CPU, 128GB max per board).

**Key hardware context:** Huananzhi X79-4D / Kllisre Dual X79-D4 OEM boards — 4 DIMM slots total (2 per CPU), dual-channel per CPU, max 128GB (4×32GB), recycled C602/B75/H61 PCH, DDR3L (1.35V) supported.

---

## Related Files

- `references/huananzhi-x79-dual-oem-boards.md` — Board specs, DIMM population, DDR3L support
- `references/penny-8k-32k-deployment-aug2026.md` — Penny deployment topology (context for why these boards)
- `references/fleet-inventory-aug2026.md` — Full ecosystem hardware inventory