# Gemini Research — 103 Findings Summary

## Rounds 1-2: Hardware Landscape
- DDR5: No relief until 2028. AI consuming >60% of DRAM. 30-50% quarterly increases.
- EVO-X2 $1,499 with 128GB is cheaper than F5A + 64GB DDR5
- R720 killed — DDR3 chokes LLMs, power hog ($170/yr idle)
- R730 replacement — DDR4 bandwidth, better idle ($120/yr), $400-500 all-in
- Tesla P40 killed — no Tensor Cores. RTX 3060 12GB ($225) or 3090 ($700)

## Rounds 3-4: GPUs & Training
- RTX 3060 12GB beats 4060 8GB — VRAM > architecture for LLM
- 2x 3060 = 24GB "poor man's 3090" via tensor parallelism
- 48GB VRAM minimum for practical QLoRA training
- CPU-only training = "practical suicide" — 100x slower
- Thunder Compute: $1.09/hr A100 80GB for cloud training

## Rounds 5-6: Power & Database
- Total fleet draw: 410W = 25% of 15A circuit
- Mini PCs throttle after 72hrs sustained — $15 cooling pad fix
- Streaming replication > logical for home lab
- PgBouncer needed at 20-30 connections. Deploy immediately.
- Ext4 + NVMe WAL > ZFS. R730 = dedicated DB only, no inference.

## Rounds 7-8: Agents & Models
- NATS > Redis > RabbitMQ for agent messaging (<20MB, handles flapping)
- Docker Swarm for container orchestration across 4 nodes
- Qwen 3.6 for code, GPT-OSS 20B for agent reasoning, Phi-4 Mini for speed
- Hybrid specialist strategy: generalist 12-14B triage + specialists 4-8B per task

## Rounds 9-10: Scraping & Pricing
- Craigslist RSS feeds + eBay API > scraping. GovDeals best second source.
- Time-Weighted Moving Average for pricing. 10 listings = statistical reliability.
- Condition multipliers: 0.3x-1.15x. Refresh GPUs weekly, workstations monthly.

## Rounds 11-14: Telegram, DR, Monitoring, TCO
- python-telegram-bot directly. InlineKeyboard for BUY/SKIP buttons.
- Patroni <30s failover. PBS local snapshots. Wasabi $0.30/month offsite.
- Netdata for real-time, Loki for logs, pgWatch2 for DB, UptimeRobot for external.
- $200 TinyMiniMicro → $500 R730+128GB → $1,000 Golden Homelab build path.
