---
name: ecosystem-triage
description: Use to detect ecosystem pressure and classify the fix.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Triage — "What's bulging and ready to pop next?"

## Purpose
Brian wants Altair to run a standing radar that answers: where is the ecosystem
screaming and about to drown, and what does it need NEXT? Classify every signal
into exactly one of three buckets:

- **[INFER]** — needs AI inference: resolve to a specific MODEL + its GPU class:

| Model | Base | Min VRAM | GPU class |
|-------|------|----------|-----------|
| Penny | Qwen 2.5 7B Q6 | 8GB+ | 6800G (Rembrandt/680M) / 780M / any 8GB+ GPU |
| Morpheus | Qwen 2.5 14B Q6 | 12GB+ | 780M / 890M mini-PC / 12GB+ GPU |
| Light Vision | gemma4:e4b FP16 | 12GB+ | 780M/890M or 12GB+ GPU |
| Code | qwen2.5-coder:32b | 24GB+ | 1x MI50 (Xeon Gold/EPYC) |
| Strong Vision | internvl2:26b Q8 | 28-30GB+ | 1x MI50 32GB |
| Prometheus 32K | gemma4:26b Q8 | 36GB+ | 2x MI50 |
| Shakespeare | llama3.3 70B Q4_K_M | 42GB+ | 2-3x MI50 |
| Prometheus 128K | gemma4:26b Q8 | 61GB+ | 2x MI50 |
| Max Vision | qwen2-vl:72b Q6 | ~90-92GB RAM | 3x MI50 |
| Embeddings/Router/Speech | infra | CPU | none |

Penny 8GB and Morpheus 12GB are BRIAN-CONFIRMED minimums. The rest (Vision,
Code, Prometheus, Shakespeare) are documented in model-fleet/references/
model-hardware-map.md but NOT yet Brian-confirmed — flag them as "documented,
pending sign-off" when triaging.

GPU classes (Brian's taxonomy): Xeon Gold 62** / EPYC 7**2-7**3 (heavy, multi-GPU
MI50), 6800G (Rembrandt APU), 780M/890M mini-PC. NOTE: EPYC 7**1 Naples = AVOIDED (locked).

- **[AGENT]** — needs a department agent moved to its own box/node
- **[SUPPORT]** — needs ecosystem-node services (searxng/scraping/video/blog-seo)

## The radar script
`/home/successbrian/workspace/scripts/ecosystem-triage.sh` — read-only, safe.
Run: `bash /home/successbrian/workspace/scripts/ecosystem-triage.sh`

## Known scream signatures → bucket mapping

| Signal | Threshold | Bucket | Fix |
|--------|-----------|--------|-----|
| Load avg | > 20 | INFER | Ollama zombie respawn → `sudo systemctl stop ollama` |
| llama-server count | >= 2 @ 400%+ CPU | INFER | same — parent ollama.service respawning |
| Hermes gateways | total > 2× distinct profiles | AGENT | gateway cascade; department isolation needed |
| DB connections | >= 40 on one db | AGENT | agents competing on shared db → split to own node |
| Disk usage | >= 80% | SUPPORT | storage support |
| systemd failed units | > 0 | SUPPORT | fix or retire the failing service |

## Department separation principle (Brian's directive, Aug 27 2026)
Two distinct node classes — do NOT confuse them:

**ECOSYSTEM NODE ("Node Echo class")** = shared services benefiting ALL agents:
- lead_scraper (521MB — NOT an agent, a shared scraping process)
- intel_hub_prod, enrichment, llm_trainer, event_intel
- SearXNG / scraping infra, video editing, blog SEO
- These do NOT get per-department isolation; the whole fleet shares them.

**DEPARTMENT NODE (one per major agent)** = isolated full stack:
- Hermes agent profile + custom code + custom PostgreSQL + custom n8n
  + custom AnythingLLM workspaces
- Major departments: Oliabo Lead (oliabo_db), TrafficStreemz (cryptostreemz),
  GotBackup, RealEstate Lead, ContactFlowCRM (contact_management)

**INFERENCE NODE** = penny workers / model runners (Aoostars, K11s, DL380s).

Goal: no major agent gets confused by another department's issues.

## Current fragmentation (the smoking gun)
Oliabo Lead was running as NINE city-split profiles (worthington, rochester,
nashville, mankato, lead, edina, duluth, chicago, atlanta) — all hitting the
shared people_unified DB. One department, nine competing writers.

## Department DBs already carved out (empty, waiting for owners)
- oliabo_db (41 tables, has data)
- contact_management (empty → ContactFlowCRM)
- cryptostreemz (empty → TrafficStreemz)
- business_intelligence, email_analytics, goal_system, sb_os (empty)
- lead_scraper (521MB, real), intel_hub_prod (153MB), llm_trainer (80MB), enrichment

## DBs that exist on the box
altair, anythingllm, business_intelligence, contact_management, cryptostreemz,
ecosystem_central, email_analytics, enrichment, event_intel, goal_system,
intel_hub_prod, lead_scraper, leads_db, llm_trainer, oliabo_db, people_unified,
postgres, sb_os.
