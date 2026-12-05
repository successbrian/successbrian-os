# R1-70B Reasoning Brain Training

DeepSeek R1-Distill-70B (or Qwen/Llama 70B distill) trained for multi-step reasoning and ecosystem analysis. Batch processor, not interactive agent.

## Hardware Requirements

- **Training**: 96GB K11 (tight but fits 4-bit ~55-65GB) or EPYC 7001P 128GB (comfortable)
- **CPU Training time**: days, not hours. Each step 20-30 min. For 500 examples, expect 5-10 days.
- **Inference**: GGUF Q4_K_M, ~35GB
- **Speed**: 3-5 tok/s on dual-channel DDR5, 8-12 tok/s on 8-channel EPYC

## Knowledge Requirements

R1-70B must deeply understand:

1. **Full business portfolio**: 11+ businesses (MLM, content, coding, affiliate, hardware)
2. **Competitor landscape**: MLM competitors, positioning for each
3. **Lead pipeline**: Scout→enrich→score→invite→handoff, database schemas
4. **Agent ecosystem**: Who does what, A2A routing, escalation paths
5. **Hardware fleet**: All nodes, specs, roles, training/inference split
6. **Training pipeline**: QLoRA lifecycle, data extraction, model queue
7. **Ecosystem communication**: A2A=urgent only, PostgreSQL=routine, email=backup
8. **Data sources**: people_unified, leads_db, llm_trainer, ecosystem_central, AnythingLLM

## Training Data Sources

- **Extraction**: `scripts/extract_r1_reasoning.py` — scans all agent state DBs for reasoning patterns (multi-step analysis, root cause, trade-offs)
- **Synthetic**: Write examples covering pipeline diagnosis, training strategy, credit depletion patterns, agent reliability analysis
- **Interactive Q&A**: Build via conversation with Brian (see `references/interactive-qa-training-method.md`)
- **Question bank**: Hourly cron generates 25 questions to ask Brian about gaps

## Output

R1 produces overnight analysis, not real-time responses:
- Pattern recognition across 1.77M leads
- Deal price prediction from historical data
- Full-stack debugging across multiple agents
- Training data extraction patterns across 62 agents
- Ecosystem optimization recommendations

Delivers via: PostgreSQL (routine), A2A (urgent only), daily email to brian.lathe@outlook.com (summary + 5 questions).
