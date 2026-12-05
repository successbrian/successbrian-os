---
name: moe-offload-inference
description: "Run frontier MoE models on commodity hardware (Colibrì)."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [colibri, lumabri, moe, inference, hardware, offload, vulkan]
    related_skills: [model-routing, llm-inference-hardware-selection, hardware-deployment-patterns]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# MoE Offload Inference (frontier models on commodity hardware)

Colibrì (JustVugg/colibri) and its P2P successor Lumabri let you run frontier
Mixture-of-Experts models — GLM-5.2 744B up to Kimi K3 2.8T — on hardware you
already own: no GPU, no hyperscaler VRAM. This skill is the verified reference for
that capability and how to match it to fleet hardware.

## When to use

- Brian asks to run a big/frontier model on the AOOSTAR / K11 / commodity boxes.
- "Can this box run model X?" — consult the roster RAM/disk table first.
- Deciding "run locally" vs API (DeepSeek credits / fleet) trade-offs.

## Core facts (verified Sep 16 2026 against the live repo)

- **Colibrì** = pure-C, zero-dependency MoE engine. Treats VRAM / RAM / NVMe as ONE
  hierarchy ("AI memory multitiering") and streams only the active experts off NVMe
  on demand (~11 GB/token for GLM-5.2). No GPU required — ever.
- **9 model families**, one C file each, same `coli chat/serve/web` front end:
  GLM-5.2/5.3 (744B), GLM-5.3-Flash (321B, vision), Inkling (975B), Kimi K3 (2.8T),
  DeepSeek V4 Flash (284B), DeepSeek V4.1 Flash (552B), Qwen3.8-Flash-Next (125B),
  Qwen3.6 (35B-A3B), OLMoE (7B).
- **Lumabri** (JustVugg/lumabri) = the P2P swarm successor: peers share storage /
  compute / replication and pull activation blocks on demand, no full model download.
  REAL — verified via GitHub repo search (web search missed it entirely).
- Author: Vincenzo Fornaro (JustVugg). Apache 2.0.
- Full per-model disk/RAM table + install/run commands: `references/colibri-model-roster.md`.

## Hardware matching rules

- **RAM is NOT the blocker most assume.** GLM-5.2 744B needs only 16 GB min / 24 GB
  comfortable (Gemini's "25 GB minimum" was wrong). Always trust the README table over
  LLM estimates.
- **Storage IS the constraint.** 744B = 372 GB on NVMe; Kimi K3 = 1.6 TB. The AOOSTAR's
  3x M.2 slots make it a viable host — a big NVMe is the one thing you must add.
- **GPU is optional and only ever speeds it up.** The opt-in Vulkan backend accelerates
  AMD iGPUs via Mesa/RADV (no CUDA/ROCm). iGPU compute is weak (12-16 CU); disk I/O is
  the real bottleneck. Measured 1.7-1.8 tok/s on a discrete RX 9070 (RDNA4).
- **Speed reality:** 0.3-2 tok/s CPU streaming. Fine for a demo/proof-of-concept, NOT a
  production deep-research path — the DeepSeek API beats it for throughput by miles.

## Serving operations (diagnose + remove)

When a Colibri serve is slow, hung, or its consumers are timing out, diagnose the
serve itself before debugging each caller — one misprovisioned model is often the
shared root cause of several "X timed out" reports.

### Diagnose a slow/hung serve

1. `ps aux | grep coli` — find the serve process; note `%CPU`, `%MEM`, `RSS`, and
   `VmSwap` (`grep VmSwap /proc/<pid>/status`). Swapping = memory-starved. A scheduler
   at 0% CPU while a child (`deepseek_v4` / model worker) churns at ~107% CPU on one
   core is the classic CPU-only signature.
2. `curl -s http://127.0.0.1:<port>/health` — returns
   `{"scheduler":{"active":N,"queued":N,"capacity":N}}`. `active:1` stuck = one request
   holding the single capacity slot; `queued>0` = backlog.
3. Read the launch flags (`ps -o cmd= -p <pid>` or the systemd `ExecStart`). The smoking
   gun is `--gpu none` on a 100B+ model: CPU-only prefill at ~0.6 tok/s means even a
   5-token probe times out client-side. Not crashed — just slow; restarting won't fix it.
4. Cascade symptom: one slow model blocks ALL its consumers (briefing generator times out
   → 429, other agents hang at their HTTP timeout). Fix the model, not the consumers.

### Remove a model from a node

1. Find the REAL weights, not source code. `find -iname '*glm*'` returns hundreds of
   false positives (transformers/diffusers/llama.cpp source, git refs, node_modules).
   Use `find /home /data /opt /srv /mnt -type f \( -name '*.safetensors' -o -name '*.gguf' \) -size +1G 2>/dev/null -printf '%s %p\n' | sort -rn`.
2. HF cache dirs are often just 12K stubs (snapshot JSON); the real weights live in a
   home dir or `AION-CORE/models/`, referenced by a systemd `ExecStart` — read the
   service file to find the canonical path.
3. Verify zero usage before deleting (telemetry request count, or `/health` active).
4. Delete weights + stubs, AND the now-dead service:
   `rm -rf <dir>; sudo rm -f /etc/systemd/system/<svc>.service; sudo systemctl daemon-reload`.
5. `df -h /` before/after and report the ACTUAL freed size.

## Pitfalls

- **Name is "Colibrì"** (Italian "hummingbird", accent on the i). Searches for
  "calibri" (the Microsoft font) get zero hits. Zero-hit → Gemini question session
  recovers the canonical name (see `knowledge-lookup`).
- **Gemini's specific numbers are unverified** — its "25 GB min" and "34 GB dense
  layers" for GLM-5.2 were both wrong vs the README's 16 GB min / 24 GB comfortable.
  Re-check every RAM/disk/price figure against the repo README or live data.
- **Verify obscure/new project names via GitHub API repo search**, not web search:
  `https://api.github.com/search/repositories?q=<name>`. Web search returned junk for
  Lumabri while GitHub found `JustVugg/lumabri` instantly.
- **Consumer M.2 NVMe pricing is absent from DealsDesk** (its DB is enterprise U.2/SAS
  + 35-42 days stale). Run a fresh market sweep; never quote an M.2 price from memory.
- **GLM-5.3 is DROPPED from k11-alpha** (removed 2026-09-28). It served at ~0.19 tok/s
  CPU-only — too slow even for single high-value calls. Full-precision download was
  deleted in a Sep 27 cleanup; the remaining int4 conversion (~24 GB) + `colibri-glm.service`
  were removed 2026-09-28. DeepSeek V4 Flash (`:8084`) followed 2026-10-04 (decision 150b-off-alpha-1004) — no Colibri serves on k11-alpha anymore; the default local model is Sonic (`qwen-a3b`, Qwen3.6-35B-A3B Q6_K, `:11439`, llama-server on 780M Vulkan).
- **Verify disk size, don't trust a quoted figure.** Brian may cite a size ("391G") from
  an earlier report; after a prior cleanup the actual remaining footprint can be far
  smaller (24 GB). Always `du -sh` + `find -printf '%s %p'` and report what you freed.

## References

- `references/colibri-model-roster.md` — exact per-model disk/RAM table, Hugging Face
  weight repos, install/run commands, Vulkan enablement, and Lumabri details.
- `references/serving-ops-and-cleanup-2026-09.md` — worked example: diagnosing the
  DeepSeek V4 Flash slow-serve (blocked briefings + Morpheus) and removing GLM-5.3.
- `references/smaller-faster-moe.md` — smaller/faster Colibri options than the 150B:
  REAP-pruned 150B is already the smallest DeepSeek MoE; Qwen3.6 (35B-A3B) is the real
  step down, OLMoE (7B) is tiny-but-weak.
