# Model Capacity Estimation from Token Usage (daily SBOS mandate)

Brian directive (2026-09-12): "at least daily, SBOS should fully examine infrastructure
needs based on tokens used by all processes. We need to know how much Chuck, how much
Penny, how much Morpheus, and all other models we need."

This is a first-class SBOS initiative: `public.initiatives` row "Infrastructure Builds"
(type `ongoing`, priority `critical`). The question "how much Penny do we need" is a
*capacity planning* question, not a gut estimate.

## The method (count → classify → derive)

1. **Count ALL LLM token usage** across the fleet (input AND output tokens).
2. **Classify each token toward its model class** — Penny=extraction/triage, Morpheus=
   analysis/scoring, Chuck=lead tagging, Shakespeare=content, etc. (see routing rules in
   SKILL.md).
3. **Derive instances needed** per model class:

```
instances_needed = (tokens/day for that class) / (tokens/day per instance)
```

A Penny 7B instance does roughly 2.5–4 tok/s on 780M, ~40–80 tok/s on RTX 3060. One
Penny-class enrichment job on ~1,000 leads ≈ 2M tokens. If the fleet is doing 4.6M
Penny-class tokens/week, that's ~2–3 enrichment-job-equivalents per week → likely ONE
Penny instance is plenty. Derive the number, do not guess it.

## Where the schema ALREADY exists (do not rebuild — reuse)

| Table | Purpose |
|---|---|
| `public.model_registry` | canonical model list (Penny/Morpheus/… + RAM/VRAM/job functions) |
| `public.ai_models` | model size/quant/ram/vram/bandwidth/deployment_status |
| `public.model_instance_needs` | **THE answer table**: `instances_needed`, `instances_current`, `ram_needed_gb`, `vram_needed_gb`, `build_priority`, `next_build_trigger` |
| `public.model_hardware_mapping` | model → hardware option → cost-per-instance (28+ Penny rows) |
| `public.named_models` | codename → base_model → size/vram/hardware/status |
| `public.deliberation_token_accounting` | live token log (`tokens_in`, `tokens_out`, `model`, `provider`, `agent_key`, `cost_usd`) |
| `public.cloud_inference_credits` | provider credits/rate-limits/cost-per-1k-tokens |

`model_instance_needs` already has a `next_build_trigger` field that accepts
`daily_needs_analysis` (was `weekly_needs_analysis`). Wire model rows to
`daily_needs_analysis` and have the daily scan recompute `instances_needed` from the
token count.

## CRITICAL: the token meter is broken (must fix BEFORE trusting any estimate)

`deliberation_token_accounting` is the only token log, and as of 2026-09-12 it is
NOT trustworthy:

1. **`tokens_out` is always 0** — 27,735 rows, every one `tokens_out=0`. A meter that
   only counts input is half a meter; you cannot size generation work from it.
2. **`model` field is always `'litellm-proxy'`** — it records the *gateway name*, not
   which model actually ran. You cannot attribute "litellm-proxy" tokens to Penny vs
   Morpheus vs Chuck until the gateway passes the real model through.
3. **~83% of all tokens are heartbeat noise** — `mavity-zero-daily` polling writes ~200
   tokens every 5 min ("is everyone alive"). 14.2M of 17M total tokens are this relay.
   Exclude health-check/relay agent_keys before counting "real work."
4. **Real volume is tiny**: 664K tokens/24h, 4.6M/7d. One day of real Penny enrichment
   dwarfs a week of current fleet LLM work.

Do NOT build the daily scan and present its output as truth until the meter is fixed.
The fix (as a project under the Infrastructure Builds initiative): (a) capture real
`model` name, (b) capture `tokens_out`, (c) filter heartbeat/relay noise. Only then does
"count tokens → classify → derive instances" produce a defensible number instead of a
July placeholder. The current `model_instance_needs` "Penny = 3 instances" is a stale
2026-07-26 guess, and it is wrong — Ollama is dead locally (Penny not loaded at all).

## Recommended sequence (Brian approved this framing)

1. Create the "Infrastructure Builds" initiative (done, id 12, critical).
2. Fix the token meter (project 1 under the initiative) — real model + tokens_out +
   noise filter.
3. Build the daily scan (project 2) — count → classify → derive → write
   `model_instance_needs`.
4. Then present "we need N Penny / M Morpheus / K Chuck" as a measured number.

## "We're not using Penny, we're using something else"

Brian's point: local Ollama is NOT running Penny/Morpheus; live inference goes through
the Kilo/OpenRouter gateway (`litellm-proxy`) using rotating free/paid cloud models.
So "how much Penny do we need" cannot be read off current usage — current usage ISN'T
Penny. The estimate must be *derived*: what Penny-class work exists (enrichment queues,
deal triage, lead tagging volumes) and how much Penny throughput would it consume if
moved off the cloud gateway onto local Penny. Count the *work*, not the current cloud
tokens.
