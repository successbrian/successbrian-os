---
name: model-fleet
description: "SuccessBrian 10-model fleet — names, sizes, jobs, routing rules, hardware requirements, and three-phase procurement path"
version: 1.0.0
tags: [models, fleet, ollama, qwen, gemma, llama, routing, procurement]
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Model Fleet — SuccessBrian Ecosystem

## The Models (Locked Jul 31, 2026)

**Current State:** Local Ollama on K11-Alpha is currently running only `nomic-embed-text` (Embeddings model) for infrastructure tasks. Actual LLM inference for agent workflows, AnythingLLM, and automation is happening via the Kilo/OpenRouter gateway using rotating free models (Groq, Gemini — DeepSeek via InstantlyClaw removed 2026-12-05) or evaluated paid options (GLM/Z-Code). The model fleet represents our target for self-hosted, token-controlled inference once hardware deployment progresses. Local models (Penny, Morpheus, etc.) are not currently loaded to preserve CPU/RAM for other worker duties.

No additions without Brian explicitly unlocking. Open to evaluating other Apache 2.0 licensed models (like Kimi K2.5, Minimax M2.5, GLM 5.3) for future fleet consideration, but current names are locked.

| # | Model | Base | Size | Minimum VRAM | Category |
|---|-------|------|------|--------------|----------|
| 1 | Penny | qwen2.5:7b | 4.7GB | 12GB+ VRAM (future 16GB target) | Extraction |
| 2 | Morpheus | qwen2.5:14b | 9.0GB | 16GB+ VRAM (meets future 16GB target) | Analysis |
| 3 | Shakespeare | llama3.3:70b-instruct-q4_K_M | 42GB | 42GB+ VRAM (e.g., 2x MI50 32GB) | Content |
| 4 | Prometheus 32K | Gemma 4 26B A4B Q8 (abliterated) | 36GB | 36GB+ VRAM (e.g., 2x MI50 32GB) | Intelligence |
| 5 | Prometheus 128K | Gemma 4 26B A4B Q8 (abliterated) | 61GB | 61GB+ VRAM (e.g., 2x MI50 32GB) | Intelligence |
| 6 | Light Vision | gemma4:e4b FP16 | 9.6GB | 16GB+ VRAM | Perception |
| 7 | Strong Vision | internvl2:26b Q8 | ~26GB | 28-30GB+ VRAM (fits one MI50 32GB) | Perception |
| 8 | Max Vision | qwen2-vl:72b Q6 | ~54GB | ~90-92GB+ RAM (fits in 96GB system with KV cache opt) | Perception & Reasoning |
| 9 | Code | qwen2.5-coder:32b | 19GB | 24GB+ GPU | Action |
| 10 | Embeddings | nomic-embed-text | 274MB | CPU | Infrastructure |
| 11 | Router | qwen2.5:1.5b | 986MB | CPU | Infrastructure |
| 12 | Speech | Edge TTS + clonevoices.ai + neuTTS | ~1GB | CPU | Infrastructure |
| 13 | Atlas | qwen2.5:72b-instruct-q6_K | ~60GB | 96GB VRAM (6× Aoostar 16GB UMA) via distllama | Deep Reasoning / Quality Gate |
| 14 | Chuck | MiniCPM5-2B | ~2GB (Q8) | CPU/RAM (~3.4GB total, no GPU) | Lead tagging (multi-label) |

*Note: These models can run on any GPU meeting the minimum VRAM requirement, or via CPU (slow). Compatible hardware in your ecosystem includes: Radeon 780M 16GB, Radeon 680M (with system RAM allocation), M40 24GB, T4 16GB, MI50 32GB, etc. Max Vision requires ~90-92GB RAM and fits in a 96GB system (e.g., three MI50 32GB cards) with KV‑cache optimizations.*

## Job Mapping

### Penny — Fast Extraction
SEO keyword extraction, N-gram extraction, lead normalization, deal triage (buy/skip/hold), content brief outlines, spam detection, batch labeling, daily metrics extraction.

### Morpheus — Deep Analysis
Competitor gap analysis, topic clustering, intent mapping, deal quality scoring, KPI analysis, lead quality scoring, market value estimation, pattern detection, agent reasoning.

### Shakespeare — Content Production
Blog posts, Substack articles, email sequences, landing pages, social media threads, video scripts, newsletters, sales pages.

### Prometheus 32K — Intelligence (32K context, abliterated)
Deep lead intelligence, competitive intel on people/companies, obituary extraction, sensitive market research, full document analysis without filtering, financial estimation, MLM compensation plan analysis, training data generation.

### Prometheus 128K — Intelligence (128K context, abliterated)
Everything Prometheus 32K does plus: full book summarization, multi-hour transcript analysis, complete competitor site ingestion, multi-source intel fusion (20+ sources), full podcast extraction, year-long financial analysis.

### Light Vision — Perception (FP16, 16GB+ VRAM)
Fast perception tasks – thumbnail validation, gross layout checks, obvious OCR/text errors, scene classification, binary pass/fail on simple visual cues.

### Strong Vision — Perception (Q8, 28-30GB+ VRAM)
Exceptional OCR (small/low-contrast/skewed text), complex document/table/form extraction, high-precision visual QA (e.g., "What is the exact model number?"), visual regression testing against mockups, reading fine print, detecting subtle UI discrepancies.

### Max Vision — Perception & Reasoning (Q6, ~90-92GB RAM)
Image enhancement / super‑resolution guidance
Multi‑frame video analysis: detect motion, identify objects/people, track changes frame‑by‑frame
Person attribute recognition: gender, estimated height, skin tone, clothing type, gait, accessories
Action recognition: “took something”, “left something”, “entered/exited area”
Competitive‑research‑style visual analysis: dissect UI/UX flows, suggest improvements, propose new camera angles or data‑collection methods
Problem‑solving feedback: when the model cannot answer, it proposes what additional data (e.g., more views, higher‑res sensor) or processing steps would be needed to solve the task.

### Code — Action
Agent self-repair (Lyra auto-fixes), script generation, PR review, config generation, Playwright test writing.

### Embeddings — Infrastructure
Lead deduplication, AnythingLLM semantic search, similar-listing detection, knowledge retrieval.

### Router — Infrastructure
Task-to-model assignment, email routing, agent dispatch, load balancing.

### Speech — Infrastructure
Agent briefings, deal alerts, pipeline status voice summaries, meeting notes.

### Atlas — Deep Reasoning / Quality Gate
Weekly lead quality audit (10-tier scoring + blocker identification), complex schema enforcement (15+ fields, nested objects, conditionals), cross-source entity resolution (property + voter + LinkedIn), nuanced lead tiering (10 tiers), sophisticated scam pattern detection (7 classes), new vertical schema teaching (1-shot), multi-source MSV canonicalization, email thread action extraction (4k context), competitive intel synthesis, financial estimation from sparse data.

**Hardware:** 6× Aoostar24-680m (96 GB aggregate UMA VRAM) via distllama  
**Context:** 4096 tokens (hard limit — 8192 OOMs at Q6_K on 16 GB UMA)  
**Throughput:** 2.5–4 tok/s aggregate; 2,000-token response = 8–13 minutes  
**Mode:** Batch-only — mutually exclusive with Penny 7B workers (VRAM conflict)  
**Schedule:** Weekly (Sat 2am–6am) or on-demand with queue drain

**Does NOT do better:** High-volume MSV parsing (use Penny), real-time chat (use Penny/cloud), creative writing (use Shakespeare), math-heavy reasoning (use Einstein (local REAP)), simple binary classification (use Penny/Morpheus).

### Chuck — Lead tagger (Q8, 32K context)

Tags each incoming lead with every campaign-topic it shows potential interest in — Oliabo, Got Backup, Real Estate (realtors/contractors/investors/lenders), health professionals, crypto, AI, life insurance, budget health, and future campaigns. Pure multi-label association: it tags, it does NOT score or rank lead quality. A lead with zero tags = junk (screening folds into the same pass). Fine-tuned on labeled examples across all campaigns. Runs on CPU/RAM (~3.4GB total at Q8 32K); no GPU required. Small, fast, always-on. Brian-named Sep 2026 — a different class of model from Penny (extraction).

**Does NOT do better:** lead quality scoring/ranking (use Morpheus/Atlas — Chuck tags interest, it does not judge quality), email / content writing (use Shakespeare/70B), deep analysis (use Morpheus), math-heavy reasoning (use Einstein (local REAP)), long-document intelligence (use Prometheus).

## Routing Rules

The Router (qwen2.5:1.5b) classifies incoming tasks:
- Extraction / triage / fast → Penny
- Analysis / patterns / scoring → Morpheus
- Content / writing / publish → Shakespeare
- Intelligence / research / sensitive → Prometheus 32K
- Long-document / multi-source / massive → Prometheus 128K
- Visual / screenshot / OCR → Vision
- Code / fix / review / script → Code
- Search / similar / dedup → Embeddings
- **Deep reasoning / quality gate / 10-tier audit / schema enforcement / entity resolution → Atlas**
- **Lead tagging / campaign-topic association → Chuck**
- "Which model?" → Router (self-reference)

## Ollama Config

```bash
OLLAMA_MAX_LOADED_MODELS=10
OLLAMA_CONTEXT_LENGTH=131072
OLLAMA_KEEP_ALIVE=24h
OLLAMA_NUM_PARALLEL=4
```

Set in `/etc/systemd/system/ollama.service.d/override.conf`.

## Quantization and Context Length Details

For exact quantization levels, context lengths, and hardware-specific notes for each model, see:
- `references/quantization-context-details.md` - Exact Q/KV settings and reasoning
- `references/model-hardware-map.md` - Detailed job mapping and hardware compatibility
- `references/vision-specs.md` - Detailed specifications for the Light, Strong, and Max Vision tiers
- `references/quantization-quality-ladder.md` - Quant quality ladder: Q8 near-lossless, bf16 vs fp16 mantissa, Q4 cliff, CPU speed deltas
- `references/gpu-preferences.md` - GPU preferences and power‑budget guidance
- `references/minicpm5-2b.md` - MiniCPM5-2B (Chuck) facts: Ollama pull, architecture, memory math, trainability
- `references/token-capacity-estimation.md` - HOW to answer "how much Penny/Morpheus/Chuck do we need" (daily SBOS mandate): count tokens → classify to model class → derive `instances_needed`. Includes the broken-token-meter findings (tokens_out always 0, model field = 'litellm-proxy', ~83% heartbeat noise) and the existing `model_instance_needs` schema.
- `references/chuck-ecosystem-gap.md` - Implementation gap: Chuck documented but no direct script invocations found; verification commands and candidate tasks.
- `references/muse-meta-api.md` - Muse (Meta's "Muse Spark" API reasoning models) — correction of the "Glimmer 30B" confabulation; specs + where it fits.

## Model Pull Commands

```bash
ollama pull qwen2.5:7b          # Penny
ollama pull qwen2.5:14b         # Morpheus
ollama pull llama3.3:70b-instruct-q4_K_M  # Shakespeare
# Prometheus: pull gemma4:26b then abliterate via obliteratus
ollama pull gemma4:e4b          # Light Vision (FP16)
ollama pull internvl2:26b       # Strong Vision (base for Q8 quantization)
ollama pull qwen2.5-coder:32b   # Code
ollama pull nomic-embed-text    # Embeddings
ollama pull qwen2.5:1.5b        # Router
ollama pull qwen2-vl:72b        # Max Vision
# Speech: Edge TTS (pip install edge-tts) + clonevoices.ai
```

## Procurement Path

Not the 6x MI50 Rome build first. The real path:

**Phase 1 — CPU/RAM nodes ($200-400 each):** Used office PCs with 32-64GB DDR4. Offload Embeddings, Router, Speech from K11. Dell Optiplex, HP EliteDesk, Lenovo ThinkCentre.

**Phase 2 — First GPU ($180-350):** One MI50 or RTX 3060. Unlocks Morpheus + Code + Vision at full speed.

**Phase 3 — GPU fleet ($1,000-2,500):** 6x MI50 Rome build. Full fleet deployment.

K11-Alpha already runs 9 of 10 models today. The bottleneck isn't GPU — it's wiring models to jobs.

## DeepSeek V4 Pro Balance-Gated Router — REMOVED 2026-12-05

RETIRED by Brian's 2026-12-05 ruling: the DeepSeek cloud lane is removed and Sonic is the base model with no balance-gated switching. The description below is kept as historical record only — do NOT rebuild or re-enable this router.

**How it works:**

1. `v4pro_router.py` checks the `successbrian_os.v4pro_balance_history` table in `ecosystem_central` every time it runs.
2. If balance >= $1.00 and available=True → switches Hermes to `deepseek-v4-pro` via `custom:DeepSeekV4Pro`.
3. If balance < $1.00 or unavailable → stays on `sonic` via `custom:Sonic`.
4. Cron job (`v4pro-balance-router`) polls every 30 minutes and auto-switches.
5. Manual overrides: `v4pro_router.py force-v4pro` or `force-sonic` locks the choice until released.

**Files:**
- `/home/agents/workspace/v4pro_router.py` — router script
- `/home/agents/workspace/v4pro_router.sql` — SQL query (columns: `available` boolean, `usd` numeric)
- `/home/successbrian/.hermes/profiles/altair/v4pro_router_state.json` — cache with model/provider/forced/last_check/balance
- Cron job `v4pro-balance-router` (30 min, recurring)

**Commands:**
- `python3 v4pro_router.py auto` — check balance and switch (cron default)
- `python3 v4pro_router.py manual` — same as auto, for human-triggered
- `python3 v4pro_router.py status` — show current state without changing
- `python3 v4pro_router.py balance` — show balance only
- `python3 v4pro_router.py force-v4pro` — lock to V4 Pro
- `python3 v4pro_router.py force-sonic` — lock to Sonic

**Table schema:** `successbrian_os.v4pro_balance_history` — columns: `id` SERIAL, `checked_at` TIMESTAMPTZ DEFAULT NOW(), `available` BOOLEAN, `usd` NUMERIC(10,2), `source` TEXT DEFAULT 'v4pro_state_checker.py'. The table lives in `ecosystem_central` DB, NOT `successbrian_os`. See `references/v4pro-router.md` for the full CREATE TABLE statement and verification procedure.

**Pitfall:** The table was missing at one point — the cron job `v4pro_state_checker` writes to it every 30 minutes, but if the table is gone, the writes fail silently. Check existence with `\d successbrian_os.v4pro_balance_history`. Column is `usd` NOT `usd_balance` (a common copy-paste error).

**Configuration:** Default model is `sonic` / provider `custom:Sonic`. V4 Pro provider was at index 2 in `custom_providers` with the DeepSeek cloud endpoint and `model: deepseek-v4-pro` — that provider entry is removed as of 2026-12-05.

Based on power‑budget, VRAM, and workload‑isolation goals, the optimal GPU choice for the DL380p Gen8 is:

* **Dual Intel Arc Pro B70 32 GB** cards, each power‑capped to ~150 W (via sysfs `/sys/class/drm/cardX/device/hwmon/hwmonX/power1_cap` or `echo 150000000 > ...`).
* Total usable VRAM: **64 GB**.
* This configuration supports:
  * Running a 4‑bit 70 B LLM (~35 GB weights + ~7 GB KV/cache) via tensor‑parallelism across both GPUs (≈ 42 GB used), leaving ~22 GB buffer for deep KV caching and partial vision acceleration.
  * Power draw: base system (CPU @ base clock, RAM, storage, fans) ≈ 300 W; two GPUs @ 150 W each = 300 W; **total ≈ 600 W**, safely under the 650 W continuous limit for a single 750 W PSU with headroom for spikes.
  * Compatibility with the existing vLLM deployment playbook and systemd unit files (no changes needed; both B60 and B70 use the same Intel Level Zero/Ze driver stack and the identical sysfs power‑capping interface).
* If the B70 32 GB cannot be sourced near its $949 MSRP, a validated fallback is **dual Intel Arc Pro B60 24 GB** cards, each capped to 150 W, providing 48 GB total VRAM (still sufficient for the 70 B 4‑bit LLM with modest KV‑cache or for running the LLM on one GPU and vision on the other).

## Pitfalls

- **Small models (1-2B) are for high-volume cheap classification/tagging — NOT targeting, NOT writing, NOT scoring.** Brian rejected a 2B for email writing (Shakespeare/70B owns that) and for lead targeting/scoring (big models already struggle at targeting). A 2B's real value is mechanical, high-volume association: tag each lead with the campaign-topics it might be interested in (multi-label), where zero tags = junk. Chuck is the lead tagger. See Chuck. Full job list + model facts + 98% tiering detail: references/chuck-tiering-and-jobs.md.
- **98% tiering rule (Brian, Sep 2026):** Chuck only does small, easy jobs a fine-tuned 2B can hit 98%+ on. Below 98% → Penny (7B) → Morpheus (14B) → Atlas (72B) — no 3B/4B rung. The 98% bar = low-ambiguity, high-signal, fixed-label-output. Verify empirically: train, measure on a held-out set, keep on Chuck only if >=98%.
- **Nothing is locked-in-stone.** Model NAMES (Penny/Morpheus/Shakespeare/Prometheus)
  are Brian's choices. Hardware specs (MI50, RTX 3060, EPYC, quants, GPU tiers) are
  agent-generated RECOMMENDATIONS, not Brian-approved decisions. Brian has never
  personally locked an MI50 or any specific GPU — treat all hardware as modifiable.
- **Abliteration pending.** Prometheus needs obliteratus run on gemma4:26b base.
- **Measurement source matters.** MSV throughput measured from `people.people.msv_date`, not `people.tasks`.
- **Context length caps.** OLLAMA_CONTEXT_LENGTH must be 131072. Default 65536 caps Prometheus 128K at half.
- **Speech stack.** NOT piper-tts, NOT ElevenLabs. Primary: Edge TTS (free). Premium: clonevoices.ai (Paul Ponna, owned). Backup: neuTTS (local).