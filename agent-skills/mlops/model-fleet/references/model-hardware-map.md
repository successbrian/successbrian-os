# Model → Job → Hardware Mapping

## Penny (qwen2.5:7b, 4.7GB)
- GPU: RTX 3060 12GB ($200) or any 8GB+ GPU
- CPU alternative: Yes, ~4 tok/s on any modern CPU
- Jobs: SEO keywords, N-grams, lead normalization, deal triage, spam detection, content outlines, metrics extraction, batch labeling, enrichment triage (predict enrichment success before running), content brief generation (from SEO keywords)
- QLoRA adapters (planned): Scraper, Social, Scoring, Hotspot, Triage (NEW), Content (NEW), SEO, Market, Enrich — see `/home/successbrian/QLORA_TRAINING_PLAN.md`
- Hunt: RTX 3060 12GB under $200, RTX 2060 12GB under $150

## Morpheus (qwen2.5:14b, 9.0GB)
- GPU: 16GB+ (780M iGPU, RX 6800, RTX 3080)
- CPU alternative: Yes, ~2 tok/s on 32GB RAM
- Jobs: Competitor analysis, topic clustering, intent mapping, deal scoring, KPI analysis, lead quality, market value, enrichment routing (which enrichment method per lead type based on profile signals)
- QLoRA adapters (planned): Intelligence, SEO, Market, Enrich, Competitor, Geo, EnrichmentRouter (NEW) — see `/home/successbrian/QLORA_TRAINING_PLAN.md`
- Hunt: RX 6800 16GB under $300, RTX 3080 12GB under $350

## Shakespeare (llama3.3:70b-q4_K_M, 42GB)
- GPU: 2-3x 32GB+ cards (MI50, V100)
- CPU alternative: Yes on 96GB RAM (K11-Alpha currently)
- Jobs: Blog posts, Substack, email sequences, landing pages, social threads, newsletters
- Hunt: MI50 32GB at $180 each (need 2-3)

## Prometheus 32K (gemma4:26b Q8, ~36GB with KV cache)
- GPU: 2x MI50 32GB
- Jobs: Deep lead intel, competitive intel, obituary extraction, sensitive research, financial estimation
- Hunt: MI50 32GB at $180 each (need 2)

## Prometheus 128K (gemma4:26b Q8, ~61GB with KV cache)
- GPU: 2x MI50 32GB
- Jobs: Book summarization, transcript analysis, multi-source intel fusion, site ingestion
- Hunt: MI50 32GB at $180 each (need 2)

## Vision (gemma4:e4b FP16, 9.6GB)
- GPU: Any 12GB+ GPU
- CPU alternative: Yes, ~2 tok/s
- Jobs: Photo evaluation, landing page QA, OCR, screenshot health checks
- Hunt: Co-locate with Penny on RTX 3060

## Code (qwen2.5-coder:32b, 19GB)
- GPU: 1x 32GB+ card (MI50)
- CPU alternative: Yes on 96GB RAM (currently on K11)
- Jobs: Agent self-repair, script generation, PR review, config generation
- Hunt: MI50 32GB at $180

## Embeddings (nomic-embed-text, 274MB)
- GPU: None (CPU only)
- Jobs: Lead dedup, semantic search, similar-listing detection

## Router (qwen2.5:1.5b, 986MB)
- GPU: None (CPU only)
- Jobs: Task-to-model assignment, email routing, agent dispatch

## Speech (Edge TTS + clonevoices.ai + neuTTS, ~1GB)
- GPU: None (CPU only)
- Jobs: Agent briefings, deal alerts, pipeline voice summaries
- Note: Edge TTS is primary (free), clonevoices.ai is premium (Paul Ponna, owned), neuTTS is backup (local)

## Atlas (qwen2.5:72b-instruct-q6_K, ~60GB)
- GPU: 6× Aoostar24-680m (96 GB aggregate UMA VRAM) via distllama
- CPU alternative: No (too slow at 72B)
- Jobs: Weekly lead quality audit, complex schema enforcement, cross-source entity resolution, nuanced lead tiering (10 tiers), scam pattern detection (7 classes), new vertical schema teaching (1-shot), multi-source MSV canonicalization, email thread action extraction, competitive intel synthesis, financial estimation
- Context: 4096 tokens (hard limit)
- Throughput: 2.5–4 tok/s aggregate
- Mode: Batch-only, mutually exclusive with Penny workers
- Hunt: 6× Aoostar24-680m + 8-port 10 GbE switch (~$3,600–$4,400)
