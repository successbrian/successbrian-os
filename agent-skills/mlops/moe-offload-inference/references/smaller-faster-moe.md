> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Smaller / faster Colibri options than the 150B

Brian asked (2026-09-30): besides the DeepSeek 150B, are there smaller/faster Colibri
models?

## Answer

- The DeepSeek V4 Flash Brian runs is already the **REAP-pruned 150B** variant
  (`puwaer/DeepSeek-V4-Flash-0731-reap-150b`, ~85 GB, 132 of 256 experts) — the
  smallest DeepSeek MoE. There is no smaller DeepSeek MoE in Colibri's roster
  (full V4 Flash is 284B, V4.1 Flash is 552B).
- Going smaller means switching families:
  - **Qwen3.6 (35B-A3B, 3B active)** — the real step down. Much smaller footprint and
    far faster decode (only 3B params fire per token). Current Qwen, fits the existing
    Penny/Morpheus Qwen stack.
  - **OLMoE (7B / 1B active, ~7 GB int8)** — tiny + instant, but an AI2 research
    model; too weak for real agentic work (smoke-test only).

## Where it lives

See `references/colibri-model-roster.md` for the full per-model disk/RAM table and
build targets (`make -C c qwen36` / `make -C c olmoe`).
