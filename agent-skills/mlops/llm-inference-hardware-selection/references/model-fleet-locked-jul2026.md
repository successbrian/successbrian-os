# Model Fleet — Locked (Jul 31, 2026)

## 10-Model Ecosystem

### Thinking Layer

| # | Name | Ollama Tag | Size | Hardware | Role |
|---|------|-----------|------|----------|------|
| 1 | Penny | qwen2.5:7b | 4.7GB | RTX 3060 12GB | Fast extraction, classification, triage |
| 2 | Morpheus | qwen2.5:14b | 9.0GB | 780M 16GB | Deep analysis, scoring, patterns |
| 3 | Shakespeare | llama3.3:70b-instruct-q4_K_M | 42GB | 2-3x MI50 | Content production, publish-ready |
| 4 | Prometheus 32K | gemma4:26b (abliterated) | 17GB | 2x MI50 | Intelligence without refusals, 32K ctx |
| 5 | Prometheus 128K | gemma4:26b (abliterated) | 17GB | 2x MI50 | Same + 128K context |

### Perception Layer
| 6 | Vision | gemma4:e4b | 9.6GB | 1x MI50 | any-to-any, image-text-to-text, visual QA |

### Action Layer
| 7 | Code | qwen2.5-coder:32b | 19GB | 1x MI50 | Agent self-repair, PR review, scripts |

### Infrastructure Layer
| 8 | Embeddings | nomic-embed-text | 274MB | CPU | Semantic search, dedup, RAG |
| 9 | Router | qwen2.5:1.5b | 986MB | CPU | Task-to-model routing |
| 10 | Speech | piper-tts | ~1GB | CPU | Agent voice output |

## Fleet is LOCKED
No additions without Brian's explicit unlock. "we will do" not "we might do."

## Ollama Config
```
Environment="OLLAMA_MAX_LOADED_MODELS=10"
Environment="OLLAMA_CONTEXT_LENGTH=131072"
Environment="OLLAMA_KEEP_ALIVE=24h"
Environment="OLLAMA_NUM_PARALLEL=4"
```

## 6-Card MI50 Allocation
```
MI50 #1-2  → Prometheus 32K (always on)
MI50 #3-4  → Prometheus 128K (on demand)
MI50 #5    → Vision + Code (co-located)
MI50 #6    → Shakespeare (when writing)
```

Penny + Morpheus on existing RTX 3060 + 780M. Embeddings/Router/Speech on CPU.

## Key Decisions
- Gemma 4 26B A4B Q8, NOT 31B dense — MoE is faster, 4B active/token
- Abliterated (Prometheus) — no refusals for intelligence work
- Qwen 3 Coder preferred over 2.5 but 2.5:32b already pulled
- EPYC 7252 ($45) over 7302 ($200) — same I/O die, inference-only
- Shakespeare on llama3.3 70B, NOT Gemma/larger — best instruction following for content
