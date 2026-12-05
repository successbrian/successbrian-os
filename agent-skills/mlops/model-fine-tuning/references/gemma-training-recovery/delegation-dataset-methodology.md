# Delegation Dataset — Methodology & Contents

Built Jul 5, 2026. 423 training examples teaching the Altair brain (Gemma 4 12B) how to delegate, verify, escalate, and coordinate across a multi-brain architecture.

Location: `/tmp/altair_delegation_train.jsonl` and `/home/successbrian/.hermes/profiles/altair/models/altair-brain-v1/delegation_dataset.jsonl`

## Dataset Composition (15 Categories)

| # | Category | Count | What it teaches |
|---|----------|-------|-----------------|
| 1 | Verification principles | 7 | Never fire-and-forget, verify with data, report numbers |
| 2 | Bug patterns → Coding Brain | 90 | psycopg2 crashes, API rate limits, config failures, training bugs, schema issues |
| 3 | Scraping → Scraping Brain | 80 | Search failures, enrichment bugs, lead quality, Instagram scraping |
| 4 | Infrastructure → Altair handles | 50 | Gateways, systemd, crons, A2A, hardware, monitoring |
| 5 | Agent coordination → Route | 40 | Which agent owns what, escalation paths, chain of command |
| 6 | Research → Altair answers | 40 | Schema knowledge, pipeline docs, ecosystem architecture |
| 7 | Multi-brain coordination | 50 | Complex scenarios spanning multiple brains |
| 8 | Conversational delegation | 50 | Natural chat where delegation happens organically |
| 9 | What NOT to delegate | 20 | Recognizing own domain, not over-delegating |
| 10 | Future architecture | 32 | 3-brain system, scaling, failure scenarios, versioning |
| 11 | Verification/re-dispatch | 45 | Delegate→verify→bad result→re-dispatch with context |
| 12 | External provider escalation | 30 | DeepSeek→KiloCode→Gemini→Grok→ChatGPT→MiniMax→Kimi |
| 13 | Freeze-and-consult | 7 | Detect conflict, freeze task, record, wait for Brian |
| 14 | Librarian role | 9 | Record everything, check AnythingLLM first, optimize, research |
| 15 | 7-AI daily sweep | 8 | Same question to 7 providers, consensus/splits/outliers |

Total: 423 examples, 1.3 MB, all valid JSONL.

## Data Sources Surveyed

To build this dataset, 6 parallel surveys were conducted:
1. All 71 Hermes agent profiles, their SOUL.md, AGENTS.md, roles, and capabilities
2. All 17 PostgreSQL databases — schemas, task routing tables (people.tasks with 2.8M rows, 22 task types, 196 agent roles)
3. All log files — error patterns, delegation triggers, failure modes across 6 weeks
4. All MD files — SOUL.md, AGENTS.md, MEMORY.md, HEARTBEAT.md, ECOSYSTEM_ARCHITECTURE.md
5. All vibe coding sites and projects — DealsDesk, Social Media Manager, MLM Department, AnythingLLM
6. AnythingLLM knowledge base — 2,996 embedded files, 8,035 chunks

## Training Plan

### v1 (in progress)
- 2,834 examples — Altair brain ecosystem knowledge
- Training on K11-Alpha CPU (96GB), ~80 hours
- Step 566/709 (80%), loss 0.40

### v1.1 (planned)
- Merge delegation dataset (423 examples) with existing 2,834
- Short LoRA pass (r=8, few epochs) on top of v1 adapter
- Should take hours, not days
- Teaches: delegation routing, verification, freeze-and-consult, provider escalation, librarian role

### Future
- Coding brain: 10,441 examples → Qwen 3.6 27B on Bravo
- Scraping brain: 5,696 examples → Qwen 2.5 7B on EPYC

## Format

Each example is a JSONL entry with system/user/assistant messages. The system prompt is consistent across all 423 examples, establishing the full ecosystem context.
