# Chinese Supplier Payment Methods (2026 Update)

## Context
For sourcing DDR3 RAM, GPUs, and other hardware from Chinese suppliers (Alibaba, AliExpress, direct vendors like Lisuan Tech, Kingspec, CMS, Kingmax).

## Payment Methods Ranked by Preference (2026)

| Method | Chinese Name | How It Works | Fees | Risk | Best For |
|--------|--------------|--------------|------|------|----------|
| **Alibaba Trade Assurance** | 支付宝担保交易 | Pay via Alibaba platform (card/ACH), released when you confirm receipt | 2-3% | **Lowest** — Alibaba mediates disputes | First orders, Alibaba Verified Suppliers |
| **Alipay International / Alipay+** | 支付宝国际版 | Cross-border via AlipayHK, KakaoPay, GCash, Touch 'n Go partners | ~2% | Low | Growing standard for cross-border |
| **WeChat Pay International** | 微信支付国际版 | Bound to overseas cards via WeChat Wallet | ~2% | Low | Suppliers with WeChat Pay merchant |
| **UnionPay International (UPI)** | 银联国际 | Direct debit/credit via UnionPay network | ~1-2% | Low | Card payments to Chinese bank accounts |
| **CIPS (Cross-Border Interbank Payment System)** | 跨境银行间支付系统 | RMB settlement, bypassing SWIFT — for T/T wires | ~$15-30 | Low | Large B2B wires, faster/cheaper than SWIFT |
| **T/T Wire (Bank Transfer)** | 电汇 / 电报汇款 | Direct USD wire to their USD correspondent bank (often HK/US branch) | $15-45 | **Medium** — no recourse if they ghost | Established relationships, large orders |
| **Wise (formerly TransferWise)** | 派安盈 / Wise | Online USD→CNY to their bank account | 0.5-1.5% | Low-Medium | Traceable but no mediation |
| **USDT / USDC (TRC20, Arbitrum, Optimism)** | 泰达币 / 加密货币 | Crypto wallet to wallet | <$0.01 | **Highest** — irreversible, no KYC | Fast settlement, trusted suppliers only |
| **Western Union / MoneyGram** | 西联汇款 | Cash pickup in China | 5-10% | **High** — zero protection | Avoid unless no other option |
| **PayPal (Goods & Services)** | 贝宝 | Only if they have business PayPal (rare) | 4-5% + FX | Low | Chargeback possible but rare acceptance |

## Practical Recommendations for Your Orders

### For $500-2,000 Orders (DDR3 RAM, GPUs)
1. **Find supplier on Alibaba** with "Trade Assurance" badge + "Verified Supplier"
2. **Pay via Trade Assurance** using US debit card or ACH (Alibaba's US bank = domestic wire)
3. **Require pre-shipment photos** of labels + gold fingers + batch codes

### For $2,000+ Orders (Bulk GPU, Mini PC fleets)
1. **Negotiate T/T wire** to their USD correspondent bank (ask for "USD account details")
2. **Use CIPS** if both banks participate (faster, cheaper than SWIFT)
3. **50% deposit, 50% on shipment** with Bill of Lading

### For Small/Quick Orders (<$500)
1. **Alipay+ / WeChat Pay link** — supplier sends payment link, you pay via Apple Pay/Google Pay
2. **USDT TRC20** if you have crypto and trust supplier (instant, <$0.01 fee)

## Red Flags (Walk Away)
- "We only accept Western Union / MoneyGram" → **scam risk high**
- "Send USDT to this wallet, then we ship" → **no recourse**
- "Pay 100% deposit before production" → **standard is 30-50%**
- No Trade Assurance on Alibaba, no Verified Supplier badge

## Supplier-Specific Notes

| Supplier | Preferred Payment | Notes |
|----------|-------------------|-------|
| **Shenzhen Kingspec / CMS / Kingmax** | Trade Assurance, T/T | Large memory specialists, USD correspondent banks |
| **Lisuan Tech** | TBD — contact sales | 4th largest GPU mfr, LX 7G100 12GB/16GB |
| **Hong Kong Yeston** | Trade Assurance | Good Trade Assurance track record |
| **Random AliExpress sellers** | Trade Assurance only | Never direct pay |

## 2026 Landscape Changes
- **mBridge / CBDC pilots** — Multi-CBDC (HK, TH, UAE, CN) for wholesale, not retail yet
- **Alipay+ / WeChat Pay International** now dominant for cross-border SME
- **CIPS adoption growing** — ask for their CIPS participant code for faster RMB wires
- **USDT/USDC ubiquitous for B2B** — stablecoin settlement standard for SME trade

## Quick Reference: Alibaba Trade Assurance Flow
1. Create Alibaba account (free)
2. Find supplier with Trade Assurance badge
3. Start order → choose Trade Assurance payment
4. Pay with US debit card, credit card, or **ACH to Alibaba's US bank** (JPMorgan/Citi)
5. Alibaba holds funds → releases when you confirm goods received OK
6. Dispute window: 30-60 days after delivery