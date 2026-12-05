# DealsDesk Model Tier Routing

## Escalation Chain

```
penny (Qwen 2.5 7B Q6, 32K ctx) → q8 (Qwen 2.5 7B Q8) → g12 (Gemma 4 12B Q6) → d32 (DeepSeek R1 32B Q6) → d70 (DeepSeek R1 70B Q8)
```

## Tier Quick Reference

| Tier | Model | RAM | Context | Workloads | Escalation |
|------|-------|-----|---------|-----------|------------|
| penny | Qwen 2.5 7B Q6 | 8GB | 32K | grunt_work | → q8 |
| q8 | Qwen 2.5 7B Q8 | 11GB | 32K | grunt_work, vibe_coding | → g12 |
| g12 | Gemma 4 12B Q6 | 14GB | 32K | grunt_work, vibe_coding (+vision) | → d32 |
| d32 | DeepSeek R1 32B Q6 | 20GB | 32K | vibe_coding, content_production | → d70 |
| d70 | DeepSeek R1 70B Q8 | 55GB | 32K | content_production, model_training | — (top) |

## Per-Agent Assignments

| Agent | Tier | Fallback |
|-------|------|----------|
| altair | penny | q8 |
| dealsdesk | penny | q8 |
| oliabo | penny | q8 |
| lyra | penny | g12 |
| meghan | d32 | d70 |

## penny Workload Coverage

**penny handles (grunt_work):**
- Data extraction from listings
- Condition classification (New/Used/Refurbished)
- Price filtering and range checks
- Deal data validation
- Pattern matching and simple enrichment
- Structured output (JSON generation)
- Simple text summarization

**penny escalates when the task requires:**
- vibe_coding → q8 (code generation, agent interactions)
- vision → g12 (image understanding, OCR)
- content_production → d32 (reports, analysis, strategic writing)
- model_training → d70 (fine-tuning, optimization)