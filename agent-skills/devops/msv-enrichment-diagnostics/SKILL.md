---
name: msv-enrichment-diagnostics
description: "Diagnostic script for MSV enrichment service health."
version: 1.0.0
tags: [enrichment, msv, diagnostics, verification, throughput]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# MSV Enrichment Diagnostics

## Purpose
Diagnostic script that distinguishes between service failure and queue exhaustion for MSV enrichment services.

## Usage
```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/devops/msv-enrichment-diagnostics/scripts/diag.py
```

## What It Checks

1. **Service status** - Checks vera_enricher, enrichment-monolith, and msv-worker services
2. **Task queue status** - Counts pending/completed vera_enrich tasks
3. **Scraper activity** - Measures emails collected and people scraped in last 24h
4. **Result breakdown** - Shows found/verified/not_found counts
5. **msv_enriched_at health** - Warns if field is unused (NULL for all records)
6. **Hourly throughput** - Shows recent activity trends
7. **Diagnosis** - Automatically classifies service state

## Key Insight
The `msv_enriched_at` field is NULL for 100% of records. Do not use it as a health metric. Use `msv_date` and `msv_result` instead.

The canonical metric is successful person writes in `people.people.msv_date`, not task status flips. The Brian-locked target is 30,000 unique people/day (1,250/hour sustained; 375/hour is behind and 62/hour is stalled). Measure rolling 5/15/30/60-minute windows and today's direct `msv_date` count. Never govern throughput from `people.tasks` completion counts.

Do not hard-code an old observed ceiling such as "~12k/day" or claim Cloudflare is the maximum-capacity bottleneck. Current fleet writes and quality fixes can change reality; diagnose from fresh output. For the full canonical metric, fleet checks, and write-quality rules, use `msv-enrichment-operations`.

## State Classification

| State | Action |
|-------|--------|
| Service inactive, pending=0, scrapers active | OK - queue exhausted, no restart needed |
| Service inactive, pending>0 | Stuck - restart service |
| Service active | Running normally |

See also: `enrichment-health-patterns` skill for diagnostic patterns.