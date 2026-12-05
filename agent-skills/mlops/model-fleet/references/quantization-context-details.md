# Quantization and Context Length Details for Model Fleet

## Penny
- **Model**: qwen2.5:7b
- **Quantization**: Q8 (always)
- **Context Length**: 32768 tokens (32K) (always)
- **Reason**: User specified "Penny is always Q8 32000 context. Always always always."
- **Hardware Target**: RTX 3060 12GB

## Morpheus
- **Model**: qwen2.5:14b
- **Quantization**: Q8 (to maximize accuracy while fitting in 16GB VRAM)
- **Context Length**: 8192 tokens (8K)
- **Reason**: User stated: "I believe the context was potentially around 8000, because I wanted a high quant and it still to fit into 16GB easily"
- **Hardware Target**: Radeon 780M 16GB (GMKtec K11 nodes)

## Shakespeare
- **Model**: llama3.3:70b-instruct-q4_K_M
- **Quantization**: Q4_K_M (as specified in model name)
- **Context Length**: 32768 tokens (32K)
- **Reason**: Matches global Ollama config OLLAMA_CONTEXT_LENGTH=131072 and model naming convention
- **Hardware Target**: 2-3x MI50

## Prometheus 32K
- **Model**: Gemma 4 26B A4B Q8 (abliterated)
- **Quantization**: Q8 (abliterated)
- **Context Length**: 32768 tokens (32K)
- **Reason**: Model name indicates 32K context; "Q8" in name specifies quantization
- **Hardware Target**: 2x MI50

## Prometheus 128K
- **Model**: Gemma 4 26B A4B Q8 (abliterated)
- **Quantization**: Q8 (abliterated)
- **Context Length**: 131072 tokens (128K)
- **Reason**: Model name indicates 128K context; "Q8" in name specifies quantization
- **Hardware Target**: 2x MI50

## Light Vision
- **Model**: gemma4:e4b FP16
- **Quantization**: FP16
- **Context Length**: 8192 tokens (8K) (typical for Gemma vision models)
-4 vision models)
- **Reason**: User specified "Light Vision: Gemma 4 E4B 8K context FP16 - if it needs 16GB VRAM, that's fine"
- **Hardware Target**: 16GB+ VRAM (accepted)

## Strong Vision
- **Model**: internvl2:26b Q8
- **Quantization**: Q8
- **Context Length**: 8192 tokens (8K)
- **Reason**: User selected Strong Vision as internvl2:26b Q8 8K context for exceptional OCR and document understanding
- **Hardware Target**: 28-30GB+ VRAM (fits one MI50 32GB)

## Vision (Legacy - kept for reference)
- **Model**: gemma4:e4b FP16
- **Quantization**: FP16
- **Context Length**: 8192 tokens (8K) (typical for Gemma vision models)
- **Reason**: Gemma 4 vision models typically use 8K context
- **Hardware Target**: Any 12GB+ GPU

## Strong Vision
- **Model**: internvl2:26b Q8
- **Quantization**: Q8
- **Context Length**: 8192 tokens (8K)
- **Reason**: User selected Strong Vision as internvl2:26b Q8 8K context for exceptional OCR and document understanding
- **Hardware Target**: 28-30GB+ VRAM (fits one MI50 32GB)

## Code
- **Model**: qwen2.5-coder:32b
- **Quantization**: Q4_K_M (typical for this model size)
- **Context Length**: 32768 tokens (32K)
- **Reason**: Matches global Ollama config and typical usage for this model
- **Hardware Target**: 1x 32GB GPU

## Embeddings
- **Model**: nomic-embed-text
- **Quantization**: N/A (embedding model)
- **Context Length**: N/A (embedding model)
- **Hardware Target**: CPU

## Router
- **Model**: qwen2.5:1.5b
- **Quantization**: Q4_K_M (typical for small models)
- **Context Length**: 32768 tokens (32K)
- **Reason**: Matches global Ollama config
- **Hardware Target**: CPU

## Speech
- **Components**: Edge TTS + clonevoices.ai + neuTTS
- **Quantization**: N/A (TTS systems)
- **Context Length**: N/A (TTS systems)
- **Hardware Target**: CPU

## Atlas
- **Model**: qwen2.5:72b-instruct-q6_K
- **Quantization**: Q6_K (locked)
- **Context Length**: 4096 tokens (4K) — hard limit
- **Reason**: 8192 OOMs at Q6_K on 16 GB UMA per node; 4K leaves comfortable margin for KV cache + activations
- **Hardware Target**: 6× Aoostar24-680m (96 GB aggregate UMA VRAM) via distllama

## Chuck
- **Model**: MiniCPM5-2B
- **Quantization**: Q8_0 (always — Brian quality #1)
- **Context Length**: 32768 tokens (32K)
- **Reason**: Lead tagger — multi-label classification of campaign-topic interest tags (tags only, never scores; zero tags = junk). Q8 near-lossless; 32K is ample for a lead record + tag output.
- **Hardware Target**: CPU/RAM (~3.4GB total at Q8 32K, no GPU). Ollama: `ollama pull openbmb/minicpm5-2b:q8_0`

## Quantization Quality Ladder (general — default Q8)

Effective precision order: **Q4 << Q6 < Q8 ≈ fp16 > bf16**.

- **Q8_0 is near-lossless**: ~0-2% benchmark drop vs fp16, ~0% perceptible on conversational/classification/tagging. The quality cliff is at **Q4 and below** (5-10%+ on hard reasoning).
- **bf16 is LOWER precision than fp16** (common trap): bf16 = 1s+8e+7m mantissa; fp16 = 1s+5e+10m. fp16 keeps more mantissa for weights in the ~0-1 range. The true quality ceiling is **fp16, not bf16** — and Q8_0 sits effectively tied with fp16 in practice.
- **Speed/RAM (CPU inference, memory-bandwidth-bound)**: Q8 = 1 byte/weight vs 2 for fp16/bf16 → ~1.5-2x faster token gen + half the weight RAM (2B model: 4GB fp16 → ~2GB Q8). On GPU the Q8 speedup is smaller (small-batch compute-bound).
- **"How much do I lose at Q8?"** — honest answer: ~0% on chat/classification, 0-2% on hard reasoning. Task-dependent; no single exact number.