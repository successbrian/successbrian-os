# HPE Gen10 Value Analysis — Aug 12, 2026

Live pricing from `public.marketplace_listings` + `dealsdesk.price_reference` on K11.

## Gen10 Server Listings (ecosystem_central, Aug 12)

| ID | Server | Price | Specs | Market Value | Spread |
|----|--------|-------|-------|-------------|--------|
| 780118 | DL360 Gen10 | $426.69 | 44C Xeon 6152, 256GB DDR4, 1.92TB SSD + 8×1.2TB SAS | $800 | 46.7% |
| 699172 | DL380 Gen10 | $440.00 | Barebones (no CPU/RAM/drives) | $720 | 38.9% |
| 285179 | DL360 Gen10 | $480.00 | 2× Xeon CPUs, 1U | $600 | 20.0% |
| 292818 | DL380 Gen10 | $680.00 | 2× Gold 6148 (40C), 2×300GB HDD | $800 | 15.0% |
| 699176 | DL380 Gen10 | $740.00 | Xeon Gold 36 cores | $900 | 17.8% |

## DDR4 ECC RAM Pricing (dealsdesk.price_reference)

| Component | Avg Price | Range | Source |
|-----------|----------|-------|--------|
| 32GB DDR4-2400 ECC RDIMM | $30 | $25-35 | Gemini Pro |
| Samsung 32GB DDR4-2933 RDIMM | $38 | $30-50 | ebay-sold |
| SK Hynix 32GB DDR4-3200 RDIMM | $42 | $33-55 | ebay-sold |
| 256GB DDR4 ECC (8×32GB) kit | $638-702 | $575-702 | multi-source consolidated |

## Gen8 vs Gen9 vs Gen10 Comparison

| Factor | Gen8 (DL380p) | Gen9 | Gen10 |
|--------|--------------|------|-------|
| Bare Price | $40-50 | $150-200 | $440+ |
| RAM Gen | DDR3 ECC | DDR4-2400 | DDR4-2666 |
| RAM $/32GB | $7-9 | $25-35 | $35-45 |
| CPU Arch | Ivy Bridge (22nm, 2013) | Haswell/Broadwell | Skylake-SP (14nm, 2017) |
| PCIe | 3.0 | 3.0 | 3.0 |
| NVMe Native | No | No | Yes (U.2 bays) |
| AVX-512 | No | No | Yes |

## The RAM Arbitrage Math

DL360 Gen10 at $426.69 with 256GB DDR4:
- RAM part-out: 8×32GB DDR4 @ $38 avg = $304 conservative, $640+ at kit pricing
- CPU: Xeon 6152 (22C/44T) ~$80-120
- 1.92TB SSD: ~$80-120
- 8×1.2TB SAS: ~$120-160
- **Total part-out: $584-1,102. Cost: $426. Minimum flip: $158.**

## Verdict

- **BUY** if listing 780118 (DL360 Gen10 at $426) is still live — RAM alone exceeds cost
- **SKIP** Gen10 for scraper/worker nodes — Gen8 at $40 does the job
- **CONSIDER** Gen10 as DB server upgrade (people_unified) — NVMe + DDR4 bandwidth
- **PREFER DL380 2U over DL360 1U** for home lab (noise), but at $426 with RAM included, tolerate the 1U

## Caveats

- Listing 780118 is from July 19 — 3+ weeks old, likely sold
- DL360 is 1U = louder fans than DL380 2U
- Xeon 6152 is Skylake-SP (1st gen Xeon Scalable), not Cascade Lake
- PCIe still 3.0 — Gen10 Plus or Gen11 needed for PCIe 4.0
- DealsDesk role doesn't exist on K11 localhost; use `altair` superuser for local queries
