> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Muse — Meta's "Muse Spark" API reasoning models

## What Muse actually is (correct the record)

- **Muse** = Meta's **"Muse Spark"** family of hosted reasoning models, accessed
  via the Meta Model API (OpenClaw's `meta` provider). NOT a local open-weights
  model — there is no GGUF to pull and no local serve.
- Model IDs: `muse-spark-1.1`, `muse-spark-1.2`, `muse-spark-1.3` (current default),
  plus `-contributor` variants of 1.2/1.3.
- **DO NOT call it "Glimmer 30B"** — that name does not exist. It was a past
  confabulation (2026-09-30). The real thing is "Muse Spark", an API-only model.

## Specs (from openclaw docs/providers/meta.md, verified 2026-09-30)

- Reasoning models (chain-of-thought) with tool-calling, streaming, text + image input.
- Context: 1,048,576 tokens (~1M); output up to 131,072 tokens.
- Pricing (Standard): ~$1.25 / $0.15 / $4.25 per M tokens (in / out / cached).
  Contributor tier is far cheaper (~$0.10 / $0.002 / $0.20).
- Meta does not publish the parameter count (hosted/closed API).

## Where it fits

- It is a CLOUD reasoning model — a diverse-provider backup for the deep-thought /
  reasoning lane, alongside DeepSeek v4-pro. NOT a swap-in for local Morpheus
  (Qwen2.5-14B) or a smaller Colibri MoE.
- Spencer (Brian's senior-advisor agent) runs ON Muse, on Meta's side.
