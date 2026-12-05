# LLM Training Pipeline — Current (Jun 17, 2026)

## Training Performance (MEASURED on K11-Alpha, Ryzen 9 8945HS, 96GB DDR5)

| Parameter | max_length=4096 | max_length=2048 |
|-----------|-----------------|-----------------|
| Step time | 435s → balloons to 30min+ | ~11 min |
| RAM usage | Thrashing (swaps) | ~28GB stable |
| 3-epoch total | 27+ days (degrading) | ~17 days |

**Thrashing pattern:** Step 1 fast, step 2 balloons to 27+ min. RAM fills, system swaps. Fix: max_length≤2048.

## CPU QLoRA Settings (Gemma 4 12B on Alpha)
max_length=2048, r=16, batch=1, grad_accum=4, bf16=False, use_cpu=True

## DB Progress Callback (MANDATORY)
db_log_start/completed/failed + DBCallback(TrainerCallback). atexit.register for crash detection.

## Critical Pitfalls
1. **stdout pipe deadlock:** Always redirect to file, never unread pipe
2. **tqdm carriage returns:** Use cat -v + tr '\r' '\n' to read progress
3. **Background notification:** Shell exits != training exits. Verify with ps.
4. **max_length=4096 kills training** on K11-Alpha

## Colab T4 Pitfalls (ALL hit Jun 17, 2026)
1. transformers 5.0.0 missing qwen3_5 — upgrade to 5.12.1
2. Disk full from prior 27B download — rm -rf cache
3. File upload path: /content/ not /content/sample_data/
4. Markdown fences cause IndentationError — raw code in Code cell
5. Ports: 8888/8889=SearXNG, use 9090 free
6. Credit check: direct api.deepseek.com/v1/balance, not LiteLLM proxy
7. T4 OOM on 27B — swap to Qwen 3.5-9B
8. Gamma Pilot: communicator not fixer. Only fixes MG/MA1/MA2.
9. OpenClaw model swap: /home/node/.openclaw/agents/[name]/agent/models.json

## Training Packages (Jun 17, 2026)
| Brain | Examples |
|-------|----------|
| Altair Qwen Coder | 3,339 |
| Meghan-CEO | 1,775 |
| Lyra Fixer | 647 |
| Gamma Pilot | 228 |
| Scraper Specialist | 1,966 |

All Qwen 3.5-9B on free T4. 27B needs Pro L4/A100.

## Lead Pipeline Flow
Scouts(SearXNG) → oliabo_leads → Vera enricher(SearXNG+regex, no credits) → people_unified
MSV fails 3x → N8N → Vera fallback (holehe/maigret)
N8N on Zero (SSH from Gamma: root@100.118.196.66)
Gamma: CPU workers + local Ollama inference. Alpha: permanent storage.

## Gamma Pilot
Communicator. Fixes only MG/MA1/MA2. Boot: self→MA1→MA2→MG→announce.
Snapshot every 15min to llm_trainer.altair.gamma_snapshots.
MA1/MA2 backup librarian if both dead.
