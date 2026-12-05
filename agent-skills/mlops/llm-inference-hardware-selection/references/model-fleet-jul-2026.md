# SuccessBrian Model Fleet — Jul 31, 2026 (LOCKED)

## Thinking Layer

| # | Model | Base | Size | Context | Hardware | Jobs |
|---|-------|------|------|---------|----------|------|
| 1 | Penny | Qwen 2.5 7B Q6 | ~8GB | 32K | RTX 3060 12GB | Extraction, classification, triage, normalization |
| 2 | Morpheus | Qwen 2.5 14B Q6 | ~11GB | 32K | 780M 16GB | Analysis, patterns, scoring, intent |
| 3 | Shakespeare | llama3.3 70B Q4_K_M | ~42GB | 24K | 2-3x MI50 | Content production, publish-ready |
| 4 | Prometheus 32K | Gemma 4 26B A4B Q8 | ~36GB | 32K | 2x MI50 | Intelligence without refusals |
| 5 | Prometheus 128K | Gemma 4 26B A4B Q8 | ~61GB | 128K | 2x MI50 | Massive-context intelligence |

## Perception Layer

| # | Model | Base | Size | Jobs |
|---|-------|------|------|------|
| 6 | Vision | Gemma 4 E4B FP16 | ~8GB | Visual QA, screenshots, OCR, listing photos |

## Action Layer

| # | Model | Base | Size | Jobs |
|---|-------|------|------|------|
| 7 | Code | Qwen 3 Coder 30B | ~25GB | Agent self-repair, PR review, script generation |

## Infrastructure Layer

| # | Model | Base | Size | Jobs |
|---|-------|------|------|------|
| 8 | Embeddings | nomic-embed-text | ~0.5GB | Semantic search, RAG, lead dedup |
| 9 | Router | Tiny classifier 1-3B | ~2GB | Task → model assignment |
| 10 | Speech | piper-tts | ~1GB | Agent voice briefings |

## Model Decision Rules

- Numbers and patterns → Morpheus
- Words facing humans → Shakespeare
- Fast and repetitive → Penny
- Other models might refuse → Prometheus
- Seeing something → Vision
- Writing or fixing code → Code
- Finding similar things → Embeddings
- Deciding which model to use → Router

## Hardware Allocation (6x MI50 Build)

```
MI50 #1-2: Prometheus 32K
MI50 #3-4: Prometheus 128K
MI50 #5:   Vision (Gemma 4 E4B FP16) — could run on 3060
MI50 #6:   Code (Qwen 3 Coder 30B)
```

Shakespeare runs on 2-3 MI50s — requires Prometheus instances to yield or uses dedicated hardware.

## Fleet is LOCKED

No additions without Brian explicitly unlocking. Source of truth: /home/agents/workspace/knowledge/models/
