# MiniCPM5-2B (Chuck) — reference

Facts gathered Sep 2026 for fleet model #14 "Chuck".

## Identity
- OpenBMB MiniCPM5-2B, dense 2B Transformer (Llama-style). Claims 2B-class open-source SOTA, competitive with 4B models on code/math/long-context/tool-use/agentic.
- License: **Apache-2.0** — fully permissive (commercial use, fine-tune, redistribute).
- Second in the MiniCPM5 series (after MiniCPM5-1B). Vision sibling: MiniCPM-V-4.6.

## Architecture (config.json)
- hidden_size 2048, 42 layers, intermediate_size 6144, 16 attention heads
- num_key_value_heads = 2 (GQA) → tiny KV cache
- vocab_size 130,560
- max_position_embeddings 131,072 → NATIVE 128K context, no rope_scaling (rope_theta 5,000,000)

## Memory math (RAM-first)
- bf16/fp16 weights: ~4GB
- KV cache: ~42KB/token → 16K ctx ~0.7GB, 32K ~1.4GB, 128K ~5.5GB
- Q8_0 weights: ~2GB (2.1GB in Ollama)
- Q8 + 32K total: ~3.4GB RAM, no GPU needed

## Quantization quality (quality-first note)
- bf16 is LOWER precision than fp16 (7-bit vs 10-bit mantissa). fp16 is the true ceiling.
- Q8_0 sits essentially at fp16 in practice — near-lossless. Real quality cliff starts at Q4_K and below.
- Q8 vs fp16 speed on CPU/RAM: ~1.5-2x (memory-bandwidth bound).

## Trainability
- Apache-2.0, and OpenBMB ships the full training ladder: MiniCPM5-2B-Base, -Midtrain, -SFT, plus final instruct. Training data open too (UltraData: math/code/SFT/RL).
- Full fine-tune on one 24GB GPU; LoRA/QLoRA on 8-16GB.

## Ollama
- `ollama pull openbmb/minicpm5-2b` (default)
- `ollama pull openbmb/minicpm5-2b:q8_0` (~2.1GB, matches the Q8 choice)
- Available tags: q8_0, q6_K, q5_K, q4_K, q4_0, f16
- Native 128K; running at 32K needs no modification. Community namespaces exist too (Maternion/minicpm5, treyleo16/minicpm5) but prefer the official openbmb/ namespace.

## Role decision (Brian, Sep 2026)
- NOT for email writing (Shakespeare/70B) and NOT for targeting/scoring (big models).
- Chosen role: batch screening / anomaly detection — flag the 3-4 records per ingest batch that don't fit.
