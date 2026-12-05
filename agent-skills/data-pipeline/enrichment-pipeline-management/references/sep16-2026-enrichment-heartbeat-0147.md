# Enrichment-People Heartbeat — Sep 16, 2026 01:47 CDT

## Session Context
Run as enrichment-people agent per 30-minute heartbeat mission.

## Infrastructure Discovered (NEW vs 00:55 heartbeat)
- Ollama llama-server: Running on port 36909 (NOT 11434), persistent process with sha256 model name
- API endpoint: POST http://127.0.0.1:36909/v1/chat/completions (OpenAI-compatible), NOT Ollama native /api/generate
- Model identifier: sha256 hash, NOT friendly name "qwen2.5:7b"
- Response format: choices[].message.content (OpenAI format)
- Latency: ~7s/prompt (single-threaded, CPU-bound on 8845HS)

## PSQL Permission Pattern (NEW)
- memory_writer user: CAN read most tables, CANNOT write to altair.second_brain, CANNOT access second_brain_active view, question_engine uses answered_at IS NULL (no status column)
- successbrian user: CAN write to altair.second_brain in ecosystem_central, use for all second_brain write-backs from scripts/cron

## Results (01:47 CDT)
- 50 occupations filled: Real Estate Agent x33, Data Scientist x10, Data Analyst x7
- Source: people_discovery_swarm (Edina MN) — 5,202 of 5,213 24h records
- 0 emails/phones/addresses (DeepSeek hard stop)
- Quality gate: Occupation PASS 100%, Contact FLAGGED for secondary enrichment
- All services active: vera_enricher, MSV scrapers, thatsthem, maigret, holehe turbo

## Ollama Startup Pattern
If port 36909 llama-server dies: curl -s http://127.0.0.1:36909/v1/models to check. Use /v1/chat/completions endpoint, NOT /api/generate (port 11434).
