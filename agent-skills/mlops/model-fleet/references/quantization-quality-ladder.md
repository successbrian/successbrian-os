# Quantization Quality Ladder (local model deployment)

Established facts for choosing a quant level. Generalizes across model families;
validated in the MiniCPM5-2B (Chuck) discussion Sep 2026.

## Quality ladder (high to low effective precision)

- **fp16** — true precision ceiling (10 mantissa bits).
- **Q8_0** — near-lossless. ~0% perceptible loss for conversational / nurture /
  email / classification; ~0-2% on hard math/code reasoning (mostly within
  measurement noise). Sits essentially level with fp16 in practice.
- **Q6_K** — good middle ground, very close to Q8.
- **Q4_K and below** — the real quality cliff. 5-10%+ degradation on hard tasks.
  Avoid for quality-first work.
- **bf16** — NOT a quality upgrade. Only 7 mantissa bits, so LOWER weight
  precision than fp16. Do not treat bf16 as the ceiling.

## Cost per 2B-class model (RAM-first, no GPU)

- fp16/bf16: 2 bytes/param (~4GB)
- Q8: 1 byte/param (~2GB)
- Q4: 0.5 byte/param (~1.5GB incl. overhead)

KV cache is unaffected by weight quant; it scales with context length and
KV-head count (see model config).

## Speed (CPU/RAM — memory-bandwidth bound)

- Q8 vs fp16/bf16: ~1.5-2x faster tokens/sec (half the bytes per weight).
- Q4 vs Q8: a further ~1.5-2x, but at real quality cost.

## Rule of thumb

Quality-first → Q8 (or fp16 for the theoretical max). Q4 only when speed/cost
dominates and the quality loss is acceptable. Never default to Q4 "lightly."
