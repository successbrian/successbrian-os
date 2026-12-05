# QLoRA Training Plan — Penny/Morpheus (Jul 27, 2026)

## Model Names
- **Penny** = Qwen 2.5 7B Q6 (extraction) — RTX 3060 12GB
- **Morpheus** = Qwen 2.5 14B Q6 (intelligence discovery) — K11 Alpha RX 780M 16GB
- Named after The Matrix characters (not Oracle, not Nemo)

## Hardware Allocation

| Machine | GPU | VRAM/UMA | Model | Task |
|---------|-----|----------|-------|------|
| Node Echo | RTX 3060 | 12GB | Penny (Qwen 2.5 7B Q6) | Extraction |
| K11 Alpha | RX 780M | 16GB | Morpheus (Qwen 2.5 14B Q6) | Intelligence discovery |
| EVO-X1 | Radeon 8060S | 64GB UMA | Qwen 3.6-35B-A3B Q6/Q8 | Advanced discovery |

## Throughput Model

| Model | Hardware | Speed | Input | Output per Cycle |
|-------|----------|-------|-------|------------------|
| Penny (Qwen 2.5 7B Q6) | RTX 3060 12GB | ~30-50 tok/s | 40 pages (bulk) | Extracted names, businesses, roles |
| Morpheus (Qwen 2.5 14B Q6) | RX 780M 16GB | ~15-25 tok/s | 8K chunks (concentrated) | Discovery flags + SearXNG queries |

**Ratio:** Penny reads 40 pages in the time Morpheus analyzes 2-3 chunks.

## Scaling Model

Multiple Penny instances scale horizontally across GPUs. Each instance scrapes 40 pages per batch continuously.

| GPUs | Penny Instances | Pages per Cycle | Cycles/day (est.) | Total Pages/Day |
|------|-----------------|-----------------|-------------------|-----------------|
| 1 | 1 | 40 | ~200 | 8,000 |
| 4 | 4 | 40 | ~200 | 32,000 |
| 8 | 8 | 40 | ~200 | 64,000 |
| 16 | 16 | 40 | ~200 | 128,000 |

**Penny ↔ Morpheus Ratio:** 1:1 — enough Morpheus to support every Penny instance.

## Penny/Morpheus Combo — Real Work Applications

| Task | How It Works | Output |
|------|-------------|--------|
| Lead Generation | Penny scrapes → extracts → Morpheus finds similar audiences | Qualified leads for pipelines |
| Market Research | Penny extracts industry data → Morpheus analyzes trends | Market intelligence reports |
| Competitive Intelligence | Penny scrapes competitor sites → Morpheus analyzes strategies | Competitor analysis briefs |
| SEO Research | Penny extracts keywords → Morpheus finds gaps | SEO opportunity list |
| Geographic Expansion | Penny extracts location data → Morpheus finds patterns | New market opportunities |
| Partnership Discovery | Penny finds businesses → Morpheus finds complementary ones | Partnership leads |
| Hiring Intelligence | Penny scrapes job postings → Morpheus finds hiring companies | Target companies |
| Technology Adoption | Penny finds companies using specific tech → Morpheus finds similar | Tech-qualified leads |
| Funding Intelligence | Penny finds companies raising money → Morpheus finds similar | Investment-qualified leads |
| Event Discovery | Penny scrapes events → Morpheus finds relevant ones | Event opportunities |

## Gemma 4 12B Option for 16GB

| Quantization | Model Size | Fits 16GB? | VRAM Left | Est. Context |
|-------------|-----------|-------------|-----------|--------------|
| Q4_0 | ~6.5GB | ✅ Easy | ~9.5GB | ~64K |
| Q4_K_M | ~7.5GB | ✅ Yes | ~8.5GB | ~48K |
| Q5_K_M | ~9GB | ✅ Yes | ~7GB | ~32K |
| **Q6_K** | **~10.5GB** | ✅ Yes | **~5.5GB** | **~24K** |
| Q8_0 | ~13GB | ✅ Tight | ~3GB | ~16K |

**Q6_K is the sweet spot** — highest quality that fits with enough VRAM for 24K context.
**Q8_0** gives best quality but only 16K context and ~3GB headroom (OOM risk).

## Recurring Review Tasks

| Schedule | Task |
|----------|------|
| Daily (8am) | Daily ecosystem training ideas review |
| Every Monday (8am) | Penny/Morpheus weekly review (alternating) |

### Alternating Weekly Schedule
- **Odd weeks:** Capacity review (instances running, demand, bottlenecks, scaling)
- **Even weeks:** Capability expansion review (new use cases, adapter ideas, pipeline patterns)

## Training Data Inventory

| File | Examples | Task | Base Model |
|------|----------|------|------------|
| `social_extraction_train.json` | 2001 | Extract handles/connections from profiles | gemma4:e4b |
| `lead_scoring_train.json` | 4001 | Score leads (realtor/health) | gemma4:e4b |
| `hotspot_analysis_train.json` | 11 | Geographic concentration | gemma4:e4b |
| `nashville_website_scrapes.json` | ~50 URLs | Raw scraped website content | N/A |
| `chicago_scraped_leads.json` | Unknown | Scraped lead data | N/A |

## Existing Adapter Configs
- `QLORA_ADAPTERS.md` — 4 adapters for gemma4:e4b (social_extraction, lead_scoring-realtor, lead_scoring-health, hotspot_analysis)

## Key Decisions

- **12GB minimum VRAM** — no 8GB GPUs, ever
- **Penny on RTX 3060** — one instance per GPU, batch mode
- **Morpheus on K11 Alpha** — Qwen 2.5 14B Q6, 16GB VRAM, 8K context max
- **EVO-X1 for advanced** — Qwen 3.6-35B-A3B Q6/Q8, 64GB UMA
- **Feedback loop** — Morpheus generates SearXNG queries, results feed back to Penny
- **Chunked input** — Penny chunks 8K context for Morpheus, never full 40-page extractions
- **Loop termination** — max iterations, diminishing results, or time budget
- **1:1 Penny-to-Morpheus ratio** — scale both together
- **Gemma 4 12B Q6_K** — alternative for 16GB intelligence discovery

## Open Questions

- How many labeled examples for scraping extraction?
- Does DealsDesk need to procure additional GPUs for training?
- What's the secondary processor model for Stage 2?
- Does the EVO-X1 need a specific GPU model for Qwen 3.6-35B-A3B?