# Model Fleet Architecture — July 2026

## Production Models

| Model | Tier | Hardware | Role | Tokens/sec |
|-------|------|----------|------|------------|
| DeepSeek V4 Pro | API | DeepSeek cloud | Meghan 4am eval, complex reasoning | N/A (API) |
| GLM 4.7 Flash Q8 | Local | EVO-X2 / 32GB node | Altair dev cycle, grading, coding | 45-60 (Halo), 15-20 (Point) |
| GPT-OSS 20B Q8 | Local | EVO-X2 / 32GB node | Agent reasoning, classification | ~40-55 (Halo) |
| Qwen 3.6 27B | Local | Bravo 96GB | Scraping brain, enrichment | ~10-15 |
| Gemma 4 12B | Local | Alpha 96GB | Altair triage brain (training in progress) | ~15-20 |
| Qwen 2.5 7B Q4 | Local | Any 8GB+ machine | Fast triage, classification, filtering | <500ms/request |

## Qwen 2.5 7B DDR3 Fleet

Strategy: Proxmox on old DDR3 server → 10 LXC containers → 10 Qwen workers.

- Each worker: 12GB RAM allocation, Qwen 2.5 Q8 (8GB model)
- DDR3-1600 bottleneck: shared bus chokes at 8-10 concurrent instances
- Single-stream: usable. Multi-instance: crawl.
- Better approach: R730 with DDR4 for multi-instance, or mini PC fleet

## Training Architecture

| Model | RAM Needed | Hardware | Notes |
|-------|-----------|----------|-------|
| GLM 4.7 Flash QLoRA | ~27GB (Q4 base + overhead) | EVO-X2 128GB | Comfortable headroom |
| GPT-OSS 20B QLoRA | ~23GB (Q4 base + overhead) | EVO-X2 128GB | Comfortable headroom |
| Both simultaneously | ~50GB total | EVO-X2 128GB | Yes, with headroom |
| Full fine-tune (either) | 60-80GB | EVO-X2 128GB | Tight but possible |

QLoRA on 64GB: possible for ONE model. Not both simultaneously.

## Model Selection Criteria

- Coding: GLM 4.7 Flash > GPT-OSS 20B > Qwen 3.6 > Gemma 4
- Reasoning: DeepSeek V4 Pro > GPT-OSS 20B > GLM 4.7 Flash
- Speed: Qwen 2.5 7B (sub-500ms) > everything else
- Cost: Qwen 2.5 7B (runs on $100 Optiplex) > local models > API

## DeepSeek API Fallback

See `references/free-llm-fallback.md` in ecosystem-orchestration skill.

Layer 1: Local models (free, unlimited)
Layer 2: Groq free tier (14,400 req/day, Qwen3 32B)
Layer 3: KiloCode + Gemini (already in provider chain)
