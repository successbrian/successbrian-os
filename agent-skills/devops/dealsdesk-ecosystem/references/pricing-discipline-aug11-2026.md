# DealsDesk Pricing Discipline

## Rule: ALWAYS Query DealsDesk First

**Before quoting any hardware price:**

```sql
SELECT category, component_name, avg_price, min_price, max_price, fetched_at 
FROM dealsdesk.price_reference 
WHERE component_name ILIKE '%search_term%' 
ORDER BY fetched_at DESC;
```

**If not tracked:** INSERT new row, THEN use the price. Never guess. Never web_search — always stale/wrong for hardware.

## Categories Tracked (as of Aug 11, 2026)

107 components across:

### CPUs
- E5-2600 v2: 2630L v2 ($8), 2643 v2 ($15), 2650 v2 ($12.50), 2667 v2 ($18), 2680 v2 ($17.50), 2690 v2 ($22), 2697 v2 ($32)
- E5-2600 v4: 2680 v4 ($21.50)
- EPYC: 7742 ($420), 7H12 ($520), 7702 ($380)
- Xeon Gold: 6240 ($120), 6248R ($240), 6258R ($280)

### Motherboards
- X9 (LGA2011/DDR3): X9SRL-F ($65), X9DRH-7F ($95), X9SRI-F ($55)
- X10 (LGA2011-3/DDR4): X10DRH-C-TLN4F ($180), X10SRL-F ($140)
- H11 (SP3/DDR4): H11SSL-i ($280), H11DSi ($350)
- X11SDV (Xeon D, 4×10GbE): 16C-TP8F ($650), 8C-TP8F ($500), 4C-TP8F ($380)
- ASRock Rack: X570D4U-2L2T ($350), B650D4U-2L2T ($420)
- Atom: A2SDi-H-TP4F ($350), A2SDi-16C-TP8F ($400)
- Consumer Z790: ASUS ProArt ($280), ASRock Taichi ($220), Gigabyte Master ($250)

### RAM
- DDR3 ECC 16GB: Samsung ($8.50), Hynix ($7.50)
- DDR3L ECC 16GB: Samsung ($9)
- DDR3 ECC 32GB LRDIMM: Samsung ($18)
- DDR4 ECC 32GB: Samsung 3200 ($45), Samsung 2933 ($38), Hynix 3200 ($42)
- DDR4 ECC 64GB: Samsung 3200 ($90)
- HP DL380 Gen9 compatible: 16GB ($15-16), 32GB 2400T ($35)

### GPUs
- Quadro K620 ($22), K1200 ($35)
- GT 710 ($18)

### NICs
- 1GbE: Intel I350-T4 4-port ($35)
- 10GbE: Intel X550-T2 ($75), X540-T2 ($45)
- 40GbE: Intel XL710-QDA2 ($85), Mellanox ConnectX-3 ($35)
- 100GbE: Mellanox ConnectX-4 ($120)
- 2.5GbE: Intel I225-T1 ($28), Realtek 4-port ($55), IOcrest 4-port ($60)

### Switches
- MikroTik CRS305 4×10G SFP+ ($130)
- MikroTik CRS309 8×10G SFP+ ($220)
- Brocade ICX6450-24P 24×1G+4×10G ($95)
- Brocade ICX7250-24 24×1G+8×10G ($180)
- Aruba S2500-24P 24×1G+4×10G ($65)

### Servers
- DL380 Gen9 8-SFF barebone ($280)
- DL380 Gen9 8-SFF configured 2×2680v4/256GB ($650)
- DL380 Gen9 24-SFF barebone ($380)

### Storage
- SAS3 SSD: PM1633a 960GB ($85), PM1633a 1.92TB ($160), PM1643a 960GB ($95), PM1643a 1.92TB ($175), HGST HUSMM1640 800GB ($65)
- SATA SSD: Intel S3610 1.6TB ($75), Intel S3710 800GB ($95)

### Accessories
- PCIe to M.2 NVMe adapter ($8)
- HP SFF caddy ($8)
- HP FlexLOM 10GbE: 561T ($55), 561FLR-T ($40)
- iLO4 Advanced license ($35)

## Key Build Templates (Verified Pricing)

### Trading Tower (DDR3, isolated)
- X9SRL-F ($65) + E5-2650 v2 ($12.50) + 8×16GB DDR3 ($68) + Quadro K620 ($22) = $168 + case/PSU/drives

### Database Server (DL380 Gen9)
- DL380 Gen9 8-SFF ($280) + 2×E5-2680v4 ($43) + 8×32GB HP DDR4 ($280) + 2×HGST 800GB SAS3 ($130) + 2×Intel S3610 1.6TB ($150) + iLO4 Adv ($35) = $918

### Inference Node (EPYC)
- H11SSL-i ($280) + EPYC 7742 ($420) + 8×32GB DDR4-3200 ($360) + Mellanox ConnectX-3 ($35) = $1,095 + case/PSU/drives
