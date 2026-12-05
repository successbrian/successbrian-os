# QLoRA Training Plan — Penny/Morpheus/Shakespeare Pipeline

## Model Architecture

| Model | Name | Base | Quant | VRAM/RAM | Task |
|-------|------|------|-------|----------|------|
| Qwen 2.5 7B Q6 | Penny | RTX 3060 12GB | Q6 | 12GB | Text extraction |
| Qwen 2.5 14B Q6 | Morpheus | RX 780M 16GB | Q6 | 16GB | Intelligence discovery |
| Gemma 4 12B Q8 | Gemma4 | RX 780M 16GB | Q8 | 16GB | Vision, audio, translation |
| Qwen 3.6-35B-A3B | (TBD) | EVO-X1 Radeon 8060S | Q6/Q8 | 64GB UMA | Advanced discovery |
| Qwen 3.6-35B-A3B | (TBD) | GMKtec K12/FIREBAT MN56 | Q4/Q6 | 64GB RAM | Advanced discovery (CPU) |
| llama3.3:70b-instruct | Shakespeare | x86 server | Q4_K_M | ~50GB RAM | Content writing, Substack, email, FlexiFunnels |

## Hardware Allocation

| Machine | GPU | VRAM/UMA | Cost | Purpose |
|---------|-----|----------|------|---------|
| Node Echo | RTX 3060 | 12GB | ~$1,229 (existing) | Penny extraction |
| K11 Alpha | RX 780M | 16GB | ~$1,229 (existing) | Morpheus + Gemma4 |
| EVO-X1 | Radeon 8060S | 64GB UMA | ~$1,399.99 | High-scale GPU inference |
| GMKtec K12 | Ryzen 7 H255 + 780M | 64GB DDR5 | ~$250 barebone | CPU inference overflow |
| FIREBAT MN56 | Ryzen 8745HS + 780M | 64GB DDR5 | ~$275 barebone | CPU inference (alternative) |
| x86 Server | None | 50GB+ RAM | TBD | Shakespeare content production |

## Penny → Morpheus → Shakespeare Pipeline

1. Penny scrapes 40 pages → extracts names/businesses → chunks into 8K pieces
2. Morpheus analyzes 8K chunks → generates SearXNG queries
3. New queries → Penny scrapes again → loop until steady state
4. Morpheus also generates lookalike audience queries for new lead discovery
5. Shakespeare (llama3.3:70b Q4_K_M) writes publish-ready content from Morpheus analysis output
6. Content goes to Substack / FlexiFunnels

## Throughput Model

- Penny: ~30-50 tok/s, reads 40 pages per cycle
- Morpheus: ~15-25 tok/s, analyzes 2-3 chunks per cycle
- Shakespeare: ~5-10 tok/s (70B on x86), writes 500-1000 words per cycle
- Ratio: 1 Penny : 1 Morpheus : 1 Shakespeare (balanced pipeline)
- Scaling: horizontal, add more Penny+Morpheus pairs as needed; Shakespeare runs on dedicated x86

## Adapter List

### Penny (Qwen 2.5 7B Q6)
1. Penny-Scraper — extract names/businesses from web pages
2. Penny-Social — extract handles/connections from profiles
3. Penny-Scoring — score leads for pipeline placement
4. Penny-Hotspot — geographic lead concentration
5. Penny-Intelligence — deep discovery / accidental intelligence
6. Penny-SEO — SEO research, keyword analysis
7. Penny-Market — market research, trends
8. Penny-Enrich — lead enrichment
9. Penny-Competitor — competitor analysis
10. Penny-Geo — geographic analysis

### Morpheus (Qwen 2.5 14B Q6)
1. Morpheus-Intelligence — deep discovery (r=64)
2. Morpheus-Market — market research (r=64)
3. Morpheus-Enrich — lead enrichment (r=32)
4. Morpheus-SEO — SEO research (r=32)
5. Morpheus-Competitor — competitor analysis (r=32)
6. Morpheus-Geo — geographic analysis (r=16)

### Gemma4 (Gemma 4 12B Q8)
11. Gemma-Vision — image analysis, screenshot processing
12. Gemma-Audio — audio transcription, audio analysis
13. Gemma-Translate — language translation, multilingual processing

### Qwen 3.6-35B-A3B (EVO-X1 / CPU mini PC)
14. Qwen36-DeepDiscovery — deep multi-source intelligence synthesis
15. Qwen36-Strategy — strategic analysis, long-horizon planning
16. Qwen36-KnowledgeGraph — entity relationship mapping, knowledge graph construction

### Shakespeare (llama3.3:70b Q4_K_M) — Content Production
17. Shakespeare-Article — long-form article drafting (Substack, blog)
18. Shakespeare-Email — email sequence generation
19. Shakespeare-Copy — FlexiFunnels copy, landing page text
20. Shakespeare-Newsletter — weekly newsletter compilation

## VRAM/RAM Budget

### 16GB (RX 780M)
- Qwen 2.5 7B Q6: ~8GB ✅
- Qwen 2.5 14B Q6: ~11GB ✅
- Gemma 4 12B Q8: ~13GB ✅ (tight)
- Qwen 3.6-35B-A3B Q4: ~17.5GB ❌

### 12GB (RTX 3060)
- Qwen 2.5 7B Q6: ~8GB ✅

### 64GB UMA (EVO-X1)
- Qwen 3.6-35B-A3B Q4: ~17.5GB ✅
- Qwen 3.6-35B-A3B Q6: ~26GB ✅
- Qwen 3.6-35B-A3B Q8: ~35GB ✅

### 50GB+ RAM (x86 Server — Shakespeare)
- llama3.3:70b Q4_K_M: ~50GB ✅ (minimum 50GB)
- llama3.3:70b Q8_0: ~65GB ✅ (requires 72GB+)

**Note:** Shakespeare (llama3.3:70b Q4_K_M) needs 50GB RAM minimum. Use Q4_K_M for content writing — Q8_0 is unnecessary for publish-ready output and requires 72GB+ RAM.

## Recurring Tasks

- Daily (8am): Daily ecosystem training ideas review
- Every Monday (8am): Penny/Morpheus weekly review (alternating)
  - Odd weeks: Capacity review (instances running, demand, bottlenecks)
  - Even weeks: Capability expansion review (new use cases, adapter ideas)
- Weekly (Friday 5pm): Shakespeare content review — check output quality, adjust prompts