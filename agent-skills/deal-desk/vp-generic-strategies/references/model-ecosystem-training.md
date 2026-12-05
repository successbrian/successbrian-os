# Altair Model Ecosystem Training

## Overview

This document explains the models used in our ecosystem, their roles, how they work together, and how to train QLoRA adapters for them. This is generic, non-domain-specific training that any agent can use to understand the model pipeline.

## The Three Models

| Model | Role | Hardware | When to Use |
|-------|------|----------|-------------|
| **Penny** (Qwen 2.5 7B Q6) | Fast extraction | RTX 3060 12GB, ~8GB VRAM | Sitemap N-gram extraction, KGR keyword extraction, metrics prep, research assistant, content brief outlines, SEO keyword clustering |
| **Morpheus** (Qwen 2.5 14B Q6) | Deep analysis | RX 780M 16GB, ~11GB VRAM | Topic cluster analysis, intent mapping, competitor gap analysis, optimization recommendations, content brief refinement, KPI analysis |
| **Shakespeare** (llama3.3:70b-instruct-q4_K_M) | Final content production | x86 server, 50GB+ RAM, Ollama | Article drafting, Substack posts, email sequences, FlexiFunnels copy, content brief finalization |

## The Pipeline

```
Competitor Sitemap
    → Penny extracts N-grams (fast, 32K ctx)
    → Morpheus analyzes patterns and finds gaps
    → KGR calculator identifies low-competition keywords
    → Morpheus maps intent and clusters topics
    → Penny extracts 8K context chunks from research data
    → Morpheus does deeper analysis on those chunks
    → Shakespeare writes the article (24K ctx)
    → Article goes to Substack / FlexiFunnels
```

## Model Selection Cheat Sheet

```
Task: Extract data from large text → Penny
Task: Analyze patterns in data → Morpheus
Task: Write content from analysis → Shakespeare
Task: Classify simple items → Penny
Task: Complex reasoning → Morpheus
Task: Publish-ready output → Shakespeare
```

## RAM Budget

| Model | RAM | When Used |
|-------|-----|-----------|
| Penny | ~4 GB | Always running (lightweight) |
| Morpheus | ~12 GB | Analysis tasks |
| Shakespeare | ~50 GB | Article writing (scheduled) |

## QLoRA Adapter Configurations

| Adapter | Rank | Alpha | Dropout | Target Modules | Use Case |
|---------|------|-------|---------|----------------|----------|
| Intelligence | 64 | 128 | 0.05 | q_proj, k_proj, v_proj, o_proj | Deep discovery, accidental intelligence |
| Market | 64 | 128 | 0.05 | q_proj, k_proj, v_proj, o_proj | Market value estimation, pricing |
| Enrich | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | Data enrichment, field normalization |
| SEO | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | SEO extraction, keyword analysis |
| Competitor | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | Competitive analysis, comparison |
| Geo | 16 | 32 | 0.02 | q_proj, k_proj | Geographic intelligence, location pricing |

### Hardware Constraints

All training runs on RX 780M 16GB VRAM. The 13B Q6 base model fits in ~11GB VRAM, leaving ~5GB for training overhead.

- Max batch size: 1 (single examples)
- Max sequence length: 2048 tokens
- Use QLoRA (4-bit NF4 quantization)
- Gradient accumulation can simulate larger batch sizes

### Training Priority Order

1. Morpheus-Intelligence — highest impact
2. Morpheus-Market — pricing intelligence
3. Morpheus-Enrich — data quality
4. Morpheus-SEO — content discoverability
5. Morpheus-Competitor — competitive positioning
6. Morpheus-Geo — regional optimization

## Key File Locations

| Resource | Location | Purpose |
|----------|----------|---------|
| Scraper patterns | /home/dealsdesk/scrapers/ | Training data extraction shapes |
| Grading logic | /home/dealsdesk/grading_engine.py | Market value prediction patterns |
| Price intelligence | /home/dealsdesk/price_intel.py, lyra_price_intel.py | Pricing model templates |
| Listing data | marketplace_listings table (34K rows) | Real training corpus |
| Supplier data | sourcing_suppliers table (18 vendors) | Normalization patterns |
| Component specs | model_provisioning_protocol.md | Cross-reference tables |
| Pipeline patterns | deal_api.py, dealsdesk_agent.py | Insert/upsert data shapes |
| Model routing | /home/dealsdesk/model_routing.yaml | Adapter routing config |
| QLoRA skill | /home/successbrian/.hermes/profiles/altair/skills/mlops/penny-morpheus-pipeline/ | Baseline for Morpheus adapters |
| AnythingLLM DB | /home/successbrian/anything-llm/server/storage/anythingllm.db | Agent knowledge base |
| A2A hub | http://100.118.53.47:18087 | Inter-agent communication |
| Knowledge bridge | ecosystem_central DB, knowledge_bridge table | Async agent communication |

## Model Naming Convention

Models are named after literary/philosophical figures that evoke their role:

- **Penny** — small, practical, gets things done (like a coin)
- **Morpheus** — sees what others miss (god of dreams)
- **Shakespeare** — the master wordsmith (god of poetry)

When naming new models, choose a figure whose domain matches the model's role. Keep names to one word, mythological or literary, evocative of the function.