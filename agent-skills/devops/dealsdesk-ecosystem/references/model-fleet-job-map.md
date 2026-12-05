# Model → System → Job Map
## SuccessBrian Ecosystem | Aug 2026

## Active Model Fleet (10 models, locked)

| # | Model | Base | Size | Role |
|---|-------|------|------|------|
| 1 | Penny | qwen2.5:7b | 4.7GB | Fast extraction, classification, triage |
| 2 | Morpheus | qwen2.5:14b | 9.0GB | Deep analysis, patterns, scoring |
| 3 | Shakespeare | llama3.3:70b-q4_K_M | 42GB | Content production, publish-ready writing |
| 4 | Prometheus 32K | gemma4:26b Q8 | ~36GB | Intelligence without refusals, 32K context |
| 5 | Prometheus 128K | gemma4:26b Q8 | ~61GB | Massive-context intelligence, 128K context |
| 6 | Vision | gemma4:e4b FP16 | 9.6GB | Visual QA, screenshots, OCR |
| 7 | Code | qwen2.5-coder:32b | 19GB | Agent self-repair, PR review, script gen |
| 8 | Embeddings | nomic-embed-text | 274MB | Semantic search, dedup, RAG |
| 9 | Router | qwen2.5:1.5b | 986MB | Task-to-model assignment |
| 10 | Speech | piper-tts | ~1GB | Agent voice output, briefings |

## Job Routing Rules

- Fast, repetitive → Penny
- Numbers and patterns → Morpheus
- Words facing humans → Shakespeare
- Other models might refuse → Prometheus
- Seeing something → Vision
- Writing or fixing code → Code
- Finding similar things → Embeddings
- Deciding which model → Router

## Ollama Configuration

OLLAMA_MAX_LOADED_MODELS=10
OLLAMA_CONTEXT_LENGTH=131072
OLLAMA_KEEP_ALIVE=24h
OLLAMA_NUM_PARALLEL=4
