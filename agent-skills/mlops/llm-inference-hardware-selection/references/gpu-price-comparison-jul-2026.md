# GPU Price Comparison — Jul 2026

## Bandwidth-Per-Dollar (the metric that drives LLM token speed)

| Card | VRAM | Bandwidth | Price (Jul 2026) | $/GB Bandwidth | Notes |
|------|------|-----------|------------------|----------------|-------|
| **AMD MI50** | **32GB** | **1,024 GB/s** | **~$180 (Chinese)** | **$0.18** | Vega 20 7nm, HBM2, passive, ROCm gfx906 |
| AMD MI60 | 32GB | 1,024 GB/s | ~$250 (Chinese) | $0.24 | 7% more compute, not worth $70 premium |
| AMD Radeon VII | 16GB | 1,024 GB/s | ~$150 | $0.15 | Best $/GB BW but 16GB limits model size |
| NVIDIA M40 | 24GB | 288 GB/s | ~$125 | $0.43 | Current fleet, no FP16, Maxwell 2015 |
| NVIDIA P40 | 24GB | 347 GB/s | ~$200 | $0.58 | Pascal, marginal M40 upgrade |
| NVIDIA P100 | 16GB | 732 GB/s | ~$175 | $0.24 | Fast but 16GB crippled for LLMs |
| NVIDIA V100 32GB | 32GB | 900 GB/s | ~$500+ | $0.56 | Volta, 2.8x MI50 price |
| NVIDIA A100 40GB | 40GB | 1,555 GB/s | ~$2,000+ | $1.29 | Still in active DC deployment |

## The 48GB Cliff
No cards between 32GB and 40GB exist at affordable prices. A100 40GB at $2K+ is the next step up. MI50 is best capacity-per-dollar until 2027-2028.

## Database
Queryable at `ecosystem_central.public.gpu_comparison` — 5 GPUs with specs and notes.
