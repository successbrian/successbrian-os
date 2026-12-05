# Tesla M40 24GB GPU Procurement (Aug 2026)

**Context:** 8-node CPU+GPU inference cluster (2 clusters × 4 nodes). Each node: 2× E5-2650 v2 + 1× Tesla M40 24GB. Have 1 M40, need 7 more.

---

## Target: NVIDIA Tesla M40 24GB

| Spec | Value |
|------|-------|
| **VRAM** | 24 GB GDDR5 |
| **Architecture** | Maxwell (GM200) |
| **CUDA Cores** | 3,072 |
| **TDP** | 250W |
| **Cooling** | **Passive** (requires active cooling mod in servers) |
| **Slot Width** | Dual-slot |
| **Length** | 267 mm |
| **Power Connector** | 8-pin (requires EPS 12V cable in servers) |
| **PCIe** | 3.0 x16 |
| **Compute Capability** | 5.2 |
| **FP32** | ~7 TFLOPS |
| **FP16** | ~0.1 TFLOPS (not native) |

---

## Market Pricing (Live Aug 2026)

| Metric | Value | Source |
|--------|-------|--------|
| **Floor (needs cooling/riser)** | **$135** | typo_sniper bin_ask, n=64 filtered |
| **7-day eBay Sold Median** | **~$190** | marketplace_backfill, n=40 |
| **Refurbisher (ServerMonkey/xByte)** | $180-220 | Tested, warranted, includes cooling |
| **Pallet/Liquidation** | $80-110 | Mixed condition, high effort |
| **Alibaba/China Direct** | $120-150 | MOQ often 5-10, no returns |

**Canonical SKUs in `sourcing_price_history`:**
- `NVIDIA-TESLA-M40-12GB` — min $85, avg $95 (separate SKU, not for this cluster)
- `NVIDIA-TESLA-M40-24GB` — min $135, avg $190

---

## Hidden Costs Per Card (Required for Server Deployment)

| Item | Cost | Required? |
|------|------|-----------|
| **Active cooling mod (12cm/13cm fan kit)** | **$40** | **YES** — M40 is passive, needs airflow |
| **EPS 12V power cable (8-pin → dual 8-pin or 8-pin)** | **$20** | **YES** — server PSU to GPU |
| **PCIe riser cable (if not direct x16)** | $15-30 | Depends on board layout |

**Total per card: +$60-70 over GPU price**

---

## All-In Cost for 7 Cards

| Source | GPU Cost (7×) | Mods/Cables (7×) | **Total** |
|--------|---------------|------------------|-----------|
| **eBay sniped (patient, 2-4 weeks)** | $945-1,120 | $420-490 | **$1,365-1,610** |
| **Refurbisher (ServerMonkey/xByte)** | $1,260-1,540 | $420-490 | **$1,680-2,030** |
| **Pallet/Liquidation** | $560-770 | $420-490 | **$980-1,260** |
| **Alibaba Bulk (MOQ 5-10)** | $840-1,050 | $420-490 | **$1,260-1,540** |

---

## Sourcing Strategy Options

| Option | Pros | Cons | Timeline |
|--------|------|------|----------|
| **eBay snipe (typo_sniper alerts)** | Lowest unit cost, no MOQ | Patience needed, cooling/cables separate | 2-4 weeks |
| **Refurbisher quote** | Tested, warranted, cooling included | Higher cost, limited stock | 1-2 weeks |
| **Pallet hunt (liquidation.com, govdeals)** | Lowest all-in possible | High effort, mixed condition, no warranty | Variable |
| **Alibaba RFQ (bulk 7-10)** | Matched batch, DDP possible | MOQ, no returns, crypto payment | 2-3 weeks |

---

## Required Accessories (Per Card — Order With GPUs)

| Item | Qty (7 cards) | Search Term | Est. Cost |
|------|---------------|-------------|-----------|
| **12cm/13cm Turbo Fan Kit for M40/P40** | 7 | "13cm Turbo Cooling Fan Assembly Tesla M40 P40" | $40 × 7 = $280 |
| **EPS 12V GPU Power Cable (8-pin)** | 7 | "EPS 12V GPU Power Cable Dell R720 R730 Tesla M40" | $20 × 7 = $140 |
| **PCIe x16 Riser (if needed)** | 0-7 | "PCIe 3.0 x16 Riser Cable 200mm" | $25 × 7 = $175 |

**Total Accessories: ~$420-595 for 7 cards**

---

## Sourcing Price History (Canonical SKUs)

```sql
-- 24GB variant (target for this cluster)
INSERT INTO sourcing_price_history (
    sku, product_type, form_factor, capacity_gb,
    min_price, avg_price, last_checked, source_url,
    specs_json, confidence_score, source_type
) VALUES (
    'NVIDIA-TESLA-M40-24GB',
    'GPU', 'PCIe 3.0 x16', 24,
    135.00, 190.00, NOW(),
    'market_aggregate_ebay_sold_7d',
    '{"vram_gb": 24, "tdp_w": 250, "architecture": "Maxwell", "memory_type": "GDDR5", "cooling": "passive", "slot_width": "dual", "length_mm": 267, "power_connector": "8-pin", "source": "eBay sold 7-day median n=64 filtered, typo_sniper bin_ask min $135", "note": "Inference target; requires active cooling mod (~$40) + EPS power cable (~$20)"}',
    85, 'market_intel'
);

-- 12GB variant (separate SKU — NOT for this cluster)
INSERT INTO sourcing_price_history (
    sku, product_type, form_factor, capacity_gb,
    min_price, avg_price, last_checked, source_url,
    specs_json, confidence_score, source_type
) VALUES (
    'NVIDIA-TESLA-M40-12GB',
    'GPU', 'PCIe 3.0 x16', 12,
    85.00, 95.00, NOW(),
    'market_aggregate_ebay_sold_7d',
    '{"vram_gb": 12, "tdp_w": 250, "architecture": "Maxwell", "memory_type": "GDDR5", "cooling": "passive", "slot_width": "dual", "length_mm": 267, "power_connector": "8-pin", "source": "eBay sold 7-day median n=40, marketplace_backfill 2026-08-14", "note": "Salvage/pallet grade common; separate SKU from 24GB"}',
    90, 'market_intel'
);
```

---

## Cluster Deployment Readiness Checklist

| Item | Status | Notes |
|------|--------|-------|
| **8× E5-2650 v2 CPUs** | ✅ Have | 2 per board × 4 boards |
| **4× Chinese X79 Boards** | ✅ Have | Huananzhi/Kllisre, 4 DIMM slots |
| **16× 32GB DDR3L-1600 8Rx4 RDIMM** | 🔄 RFQ sent | 128 GB/board max |
| **1× Tesla M40 24GB** | ✅ Have | Need 7 more |
| **7× Tesla M40 24GB** | ❌ Need | $945-1,540 GPU + $420 mods |
| **7× Active Cooling Fan Kits** | ❌ Need | $280 |
| **7× EPS 12V Power Cables** | ❌ Need | $140 |
| **4U Rack Cases (×4)** | ❌ Need | ~$80-150 each |
| **1200W PSUs (×4)** | ❌ Need | ~$100-150 each |
| **PCIe Risers (if needed)** | ❓ TBD | Board layout dependent |

---

## Next Actions

1. **Choose sourcing path** for 7× M40 24GB (eBay snipe / refurbisher / pallet / Alibaba)
2. **Order cooling mods + power cables** with GPU order (bundle shipping)
3. **Verify board PCIe layout** — confirm if risers needed for M40 dual-slot
4. **Source 4U cases + 1200W PSUs** for 4 nodes
5. **Update `inv_builds`** with actual specs as parts arrive

---

## Related Files

- `references/ddr3-ram-procurement-aug2026.md` — Session 1: DDR3 RAM basics
- `references/ddr3-ram-procurement-aug2026-session2.md` — Session 2: Board reality, RFQ, Chinese payment methods