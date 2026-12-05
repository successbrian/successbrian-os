# Interactive Q&A Training Method

When source agents are offline (Gamma, any unreachable profile) and existing data is thin, build training data through interactive Q&A with Brian.

## Method

1. Start with what you know — SOUL.md, AGENTS.md, existing scripts, config files
2. Ask Brian one question at a time about the agent's role, responsibilities, and protocols
3. Each answer becomes a training pair: Brian's statement → agent's response
4. After 10-15 core pairs, generate synthetic variations (rephrase questions 3-5 ways, cycle through responses)
5. Target 200+ examples for solid QLoRA retention on 9B-27B models

## Case Study: Gamma Pilot (10 → 252)

Gamma Pilot was initially 10 identity examples from our knowledge. Through 40+ rounds of Q&A with Brian:
- Boot sequence (self → MA1 → MA2 → Meghan-Gamma → announce)
- Linux forensics for finding agents among 100+ shared clients
- DeepSeek API failover chain (OpenRouter → Google → Kilo Code → local CPU)
- 15-minute snapshots to Alpha PostgreSQL
- Daily email at 1200 UTC to brian.lathe@outlook.com
- Discrepancy detection with raw evidence to Meghan+Lyra+Altair
- Lyra accountability (3-strike escalation)
- Boss mode when all APIs depleted
- Communicator role clarity: observes via SSH, communicates findings, fixes only MG/MA1/MA2

## Case Study: R1-70B Reasoning (67 examples, building)

Same method applied to the R1-70B distill:
- Pipeline root cause analysis chains
- Hardware strategy comparisons
- MLM business and competitor knowledge
- A2A communication protocol
- DeepSeek credit pattern recognition

## Scripts

- `scripts/build_gamma_training.py` — builds Gamma Pilot training from interactive Q&A pairs
- `scripts/extract_r1_reasoning.py` — scans agent DBs for chain-of-thought reasoning patterns
