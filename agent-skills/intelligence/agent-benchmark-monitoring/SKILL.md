---
name: agent-benchmark-monitoring
title: Monitor agent eval platforms for competitive intel
description: Track agent performance on Harness Arena and AA benchmarks.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Agent Benchmark Monitoring

Track how our agents (Hermes/OpenClaw/modified-Hermes) perform against competitors on blind evaluation platforms.

## Why This Matters

Our agents are already in the Arena (harness-arena.ai) alongside Claude Code, Codex CLI, OpenClaw, OnDemand, opencode. With only ~200 runs, every score shapes the leaderboard permanently. AA evaluations (artificialanalysis.ai/evaluations) run the same infrastructure — same intelligence, broader coverage.

## Monitoring Cadence

- **Weekly** (10 min): Skim evaluate page for new tasks, note which harnesses/models compete. Check leaderboard for our position.
- **Monthly** (30 min): Deep-dive AA evaluation leaderboards in our domain (AA-Briefcase, GDPval-AA v2, EnterpriseOps-Gym, APEX-Agents, AA-AnalystAgent).
- **Quarterly**: Assess whether our benchmark submission strategy needs updating.

## Work Within Constraints

No login? No problem. Evaluate page and AA evaluations are publicly browseable. Score-based rankings require sign-in but task browsing and leaderboard scanning do not. **Do the things we can do.**

## AA Benchmarks Mapped to Our Domain

See `references/aa-benchmark-domain-map.md` for the full mapping of Artificial Analysis benchmarks to our ecosystem workflows.

## Key Findings (Sept 19 2026)

- Harness Arena built on Artificial Analysis infrastructure — monitoring AA = monitoring Arena
- OnDemand (app.on-demand.io) = agent-as-a-service platform, middle-tier infrastructure
- 5+ AA benchmarks directly overlap with deal analysis, enrichment pipelines, and enterprise workflows
- Custom benchmark submission possible via Optima — Excel format with prompts, rubrics, deliverables

## Custom Benchmark Prep

When ready to submit: prepare Excel datasets with columns: task_id, prompt, system_prompt, rubric, expected_deliverables, reference_material, category. Use real tasks from our workflows (deals, leads, enrichment) for domain-relevant scoring.

## AA Benchmark → Our Domain Map

See `references/aa-benchmark-domain-map.md`.

**High**: AA-Briefcase (deal analysis), GDPval-AA v2 (business tasks), EnterpriseOps-Gym (enrichment), APEX-Agents (multi-source), AA-AnalystAgent (market analysis).

**Medium**: AutomationBench-AA (automation), GDP.pdf (long docs).

Key insight: Harness Arena is built on AA infrastructure — monitoring AA = monitoring Arena.