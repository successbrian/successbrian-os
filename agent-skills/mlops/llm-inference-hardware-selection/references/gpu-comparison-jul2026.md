# GPU Comparison — Secondary Market (Jul 31, 2026)

Data stored in `ecosystem_central.public.gpu_comparison`. All prices are estimated used market as of July 2026.

| Model | VRAM | Bandwidth | Price Est | $/GB BW | FP16 | Arch | Notes |
|-------|------|-----------|-----------|---------|------|------|-------|
| AMD MI50 | 32GB | 1,024 GB/s | $180 | $0.18 | 26.8 TF | Vega 20 7nm | Best value. Chinese market. Passive cooling. ROCm gfx906. |
| NVIDIA V100 | 32GB | 900 GB/s | $500+ | $0.56 | 28.0 TF | Volta 12nm | 2.8x MI50 price for less bandwidth |
| NVIDIA P100 | 16GB | 732 GB/s | $175 | $0.24 | 19.0 TF | Pascal 16nm | Fast but 16GB cripples model size |
| NVIDIA P40 | 24GB | 347 GB/s | $200 | $0.58 | 0.18 TF | Pascal 16nm | Marginal over M40 |
| NVIDIA M40 | 24GB | 288 GB/s | $125 | $0.43 | None | Maxwell 28nm | Current fleet. No FP16. |

## Build: K11-Zeus
Entry in `ecosystem_central.public.owned_hardware` (id=10, status=planned).
- 6x AMD MI50 32GB HBM2 (192GB VRAM total)
- H11DSi-NT2 + 2x EPYC 7252
- 512GB DDR4-2933 RDIMM
- 4028GR-TRT GPU chassis

## Query
```sql
SELECT model, vram_gb, bandwidth_gbps, price_est, notes 
FROM public.gpu_comparison 
ORDER BY bandwidth_gbps DESC;
```
