# Model Hosting Needs Tracking — Reference

## System Overview

DealsDesk tracks the source of truth for ecosystem LLM model hosting needs.
Altair feeds need data weekly. DealsDesk builds systems after the update.

## Key Tables

| Table | Purpose |
|-------|---------|
| `ai_models` | Model registry — source of truth for all models |
| `model_instance_needs` | Tracks how many instances of each model are needed |
| `ai_compute_capacity` | Tracks current hosting capacity per machine |

## Model Registry (ai_models)

| Model | RAM/Instance | VRAM/Instance | Status | Purpose |
|-------|-------------|---------------|--------|---------|
| penny | 11GB | 9GB | active | Base workhorse — scraping, extraction, classification |
| q8 | 11GB | 9GB | standby | Quality grunt work — agent interactions, code generation |
| g12 | 14GB | 16GB | standby | Mid-tier with vision — image understanding, OCR |
| d32 | 20GB | 24GB | standby | Complex agent work and content production |
| d70 | 55GB | 48GB | standby | Flagship — model training, highest quality inference |

**Penny RAM correction:** 8GB was wrong. 32K context requires 11GB system RAM (weights + KV cache + overhead). VRAM stays 9GB.

## Instance Needs (model_instance_needs)

| Model | Needed | Current | Planned | Priority | Target Machine |
|-------|--------|---------|---------|----------|----------------|
| penny | 3 | 0 | 3 | high | K12 or EVO-X2 (96GB+) |
| q8 | 1 | 0 | 1 | medium | K11 Alpha (64GB) |
| g12 | 1 | 0 | 1 | medium | K11 Alpha (64GB) |
| d32 | 1 | 0 | 1 | low | K11 Alpha (64GB) |
| d70 | 1 | 0 | 1 | low | K12 or EVO-X2 (96GB+) |

## Altair Weekly Analysis (Mondays 6am)

1. Check current usage from past 7 days
2. Check capacity from ai_compute_capacity
3. Identify gaps (instances_needed vs instances_current)
4. Calculate new needs
5. Determine target machines based on RAM/VRAM requirements
6. Update model_instance_needs
7. Set next_build_trigger
8. Log to system_operations_log

## DealsDesk Build Sequence

1. Read pending needs (status = 'pending', instances_planned > 0)
2. Determine build requirements (total RAM, VRAM per machine type)
3. Check budget via budget_envelopes
4. Generate build plan (machine type, quantity, cost, timeline)
5. Execute build plan (Brian's labor = $0)
6. Update status to 'built'
7. Trigger next weekly analysis

## Machine Type Mapping

| RAM/VRAM per instance | Target Machine |
|-----------------------|----------------|
| 11GB RAM, 9GB VRAM (penny) | K12 or EVO-X2 (96GB+) |
| 11GB RAM, 9GB VRAM (q8) | K11 Alpha (64GB, 1 instance max) |
| 14GB RAM, 16GB VRAM (g12) | K11 Alpha (64GB, 1 instance max) |
| 20GB RAM, 24GB VRAM (d32) | K11 Alpha (64GB, 1 instance max) |
| 55GB RAM, 48GB VRAM (d70) | K12 or EVO-X2 (96GB+) |

## Penny RAM Math (32K context, Qwen 2.5 7B Q6)

| Component | FP16 KV Cache | Q6 KV Cache |
|-----------|--------------|-------------|
| Model weights | 5.25 GB | 5.25 GB |
| KV cache (32K) | 7.81 GB | 3.91 GB |
| Activations | ~1.5 GB | ~1.5 GB |
| Overhead | ~1.0 GB | ~1.0 GB |
| **Total** | **~15.6 GB** | **~11.7 GB** |

Even with aggressive Q6 KV cache quantization, minimum RAM is 11GB per instance.

## Key Principle

Brian's labor = $0. No labor cost factored in for Brian's builds.