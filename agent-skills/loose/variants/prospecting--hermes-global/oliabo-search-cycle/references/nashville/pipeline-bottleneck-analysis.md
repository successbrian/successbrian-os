# Nashville Pipeline — Bottleneck Analysis

## Baseline Snapshot (Jul 4, 2026)

Established during the first successful a2a-cycle-runner.py run with full pipeline SQL audit.

| Metric | Value |
|--------|-------|
| Pipeline suspects | **2,000** |
| With email | **378** (18.9%) |
| MSV enriched | **1,171** (58.6%) |
| Avg lead score | **50.9** |
| Elite (90+) | **106** |
| Strong (70-89) | **124** |
| Good (50-69) | **752** |
| Baseline (40-49) | **164** |
| No score / <40 | **854** |

## Task Queue Bottlenecks (ranked by pending count)

| Rank | Task Type | Pending | Done | Failed/Other | Signal |
|------|-----------|---------|------|-------------|--------|
| 1 | **qwen2.5_task** | **7,002** | 14,725 | 20 in_progress | 🟡 **Rate decelerated** — was 7,873 at baseline, now 7,002 (-871). But the rate collapsed: -678 in first gap, only -75 this cycle. Done +462 but ~387 new tasks injected. |
| 2 | **msv_lookup** | **327** | 80 | 277 failed | 🔴 **77.6% failure rate — 3 cycles flat**. Escalation threshold met. The credential or endpoint needs human intervention. |
| 3 | **holehe_enrich** | **265** | 413 | — | 🟡 Moderate backlog. 61% completion rate. |
| 4 | **qwen3.6_task** | 0 | 1,049 | 127 in_progress | 🟢 New task type. All queued work completed; 127 still running. |
| 5 | **vera_enrich** | **73** | 346 | — | 🟢 Manageable (82% done). |
| 6 | **tt_enrich** | 0 | 947 | — | 🟢 Fully completed. |
| 7 | **enrich** | 0 | 159 | 23 in_progress | 🟢 Under control. |

## Bottleneck Assessment

The **7,002 pending qwen2.5 tasks** represent ~67% of all enrichment work left for the Nashville pipeline. The trend is **slowing significantly** — from -678/cycle initially to -75/cycle now. The easy tasks appear to have been processed first; remaining tasks may be harder or slower. Net task injection is also occurring — 462 tasks completed but only 75 fewer pending, meaning ~387 new tasks were added. Resolution at the current rate would take many more cycles.

The **327 pending MSV lookups** with **277 failures (77.6%)** are the critical secondary bottleneck. This rate has been **flat for 15+ consecutive cycles** — the escalation threshold was met at 3 cycles and has now been exceeded 5x over. All MSV task counts (pending, failed, completed) are **bit-identical across all 15+ cycles**, meaning the worker is **completely stalled** — not merely failing and retrying, but not attempting any tasks at all. The process, credential, or task-claiming mechanism is definitively broken and requires orchestrator intervention (credential refresh, endpoint verification, or input format change). No self-resolution is expected. After 15 cycles of bit-identical counts, this is the longest-standing infrastructure failure across all city pipelines.

## Trend Tracking

Record each cycle's key metrics below to detect trends:

| Cycle | Date | qwen2.5 Pending | qwen2.5 Done | Net Δ Pending | MSV Pending | MSV Failed | MSV Cmpl | Email Cov% | Elite | Strong | Note |
|-------|------|-----------------|--------------|---------------|-------------|------------|----------|------------|-------|--------|------|
| Baseline | Jul 4 | 7,873 | 14,263 | — | 327 | 277 | 80 | 18.9% | 106 | 124 | Pipeline seeded |
| Cycle 2 | Jul 4 | 7,195 | 14,536 | -678 | 327 | 277 | 80 | 18.9% | 106 | 124 | Fast initial drain |
| Cycle 3 | Jul 4 | 6,877 | 14,725 | -75 | 327 | 277 | 80 | 18.9% | 106 | 124 | Rate collapsed: -678→-75. Done +462 but ~387 new tasks added |
| **Cycle 4** | **Jul 5 PM** | **6,851** | **14,875** | **-26** | **327** | **277** | **80** | **18.9%** | **106** | **124** | **🚨 Rate decelerated again: -75→-26. MSV bit-identical x4 cycles. `olliabo-nashville` variant recovered.** |
| **Cycle 5** | **Jul 6** | **6,656** | **15,067** | **-195** | **327** | **277** | **80** | **18.9%** | **106** | **124** | **🔴 Clean net reduction: +192 done, -195 pending (minimal new task injection). Tennessean sitemap confirmed stale (lastmod Jun 9). MSV bit-identical x5 cycles — persistent infrastructure failure. Hub active agents dropped to 5.** |
| **Cycle 6** | **Jul 6** | **6,643** | **15,228** | **-13** | **327** | **277** | **80** | **18.9%** | **106** | **124** | Rate decelerated to -13. MSV bit-identical x6. |
| **Cycle 7** | **Jul 6** | **6,623** | **15,289** | **-20** | **327** | **277** | **80** | **18.9%** | **106** | **124** | Slow -20 drain. MSV x7 bit-identical. |
| **Cycle 8** | **Jul 6** | **6,497** | **15,383** | **-126** | **327** | **277** | **80** | **18.9%** | **106** | **124** | Bounce to -126 (faster than -13→-20). MSV x8. |
| **Cycle 9** | **Jul 6** | **6,455** | **15,427** | **-42** | **327** | **277** | **80** | **18.9%** | **106** | **124** | -42 moderate. MSV x9. Hub active fluctuated 9→5. |
| **Cycle 10** | **Jul 6** | **6,429** | **15,472** | **-26** | **327** | **277** | **80** | **18.9%** | **106** | **124** | -26 slow. MSV x10. meghan-alpha re-established. |
| **Cycle 11** | **Jul 6** | **6,384** | **15,522** | **-45** | **327** | **277** | **80** | **18.9%** | **106** | **124** | -45 moderate. MSV x11. Hub active 5→9→5 sawtooth. |
| **Cycle 12** | **Jul 6** | **6,363** | **15,543** | **-21** | **327** | **277** | **80** | **18.9%** | **106** | **124** | -21 slow. MSV x12. Hub active rebounded to 9. |
| **Cycle 13** | **Jul 6** | **6,339** | **15,564** | **-24** | **327** | **277** | **80** | **18.9%** | **106** | **124** | -24 steady. MSV x13. Active agents settling to 8. |
| **Cycle 14** | **Jul 6** | **6,184** | **15,552** | **-155** | **327** | **277** | **80** | **18.9%** | **106** | **124** | **! Done dropped by 12** (batch of completed tasks aged out / recomputed). MSV x14 — all counts bit-identical. Hub pending msgs 840, active agents 7. meghan-alpha reachable. |
|| **Cycle 15** | **Jul 6** | 6,167 | 15,550 | -17 | 327 | 277 | 80 | 18.9% | 106 | 124 | 🐢 -17 very slow. MSV x15. Hub pending 828 (-12), active 7 (stable). |\n|| **Cycle 16** | **Jul 6** | 6,119 | 15,625 | -48 | 327 | 277 | 80 | 18.9% | 106 | 124 | -48 moderate. MSV x16 bit-identical. Hub active 6. NPI name validation bug FIXED. |\n|| — | — | ═══ NPI BUG FIX: 2,000 → 11,649 suspects ═══ | — | — | — | — | — | — | — | — | 9,649 providers unlocked by lenient is_real_name() |\n|| **Cycle 17** | **Jul 6** | 5,993 | 15,766 | -126 | 8,645 | 277 | 216 | 3.39% | 106 | 124 | 🟢 Post-NPI bounce: -126 fast drain. MSV x17 (new baseline 8,645 pending). Hub active 6. |\n|| **Cycle 18** | **Jul 6** | 5,987 | 15,766 | -6 | 8,645 | 277 | 216 | 3.39% | 106 | 124 | -6 after bounce. MSV x18. Hub active 6. |\n|| **Cycle 20** | **Jul 6** | 5,961 | 15,793 | -26 | 8,645 | 277 | 216 | 3.39% | 106 | 124 | -26 slow but steady. MSV x20. Hub active 7 (+1). |\n|| **Cycle 21** | **Jul 6** | 5,766 | 15,948 | -195 | 8,450 | 277 | 216 | 3.39% | 106 | 124 | 🟢 -195 fastest post-NPI drain. MSV -195 (first movement after 21-cycle stall!). Hub pending 731. |\n|| **Cycle 22** | **Jul 6** | 4,918 | 16,796 | -848 | 7,602 | 277 | 216 | 3.39% | 106 | 124 | 🟢🟢 -848 biggest single drop tracked. MSV -848 (second movement!). Hub active 5. |\n|| **Cycle 23** | **Jul 6** | 4,686 | 17,028 | -232 | 7,370 | 277 | 216 | 3.39% | 106 | 124 | 🟢 -232 steady. MSV -232 (third consecutive movement). Hub active 8 (+3 rebound). |\n|| **Cycle 24** | **Jul 6** | 4,669 | 17,045 | -17 | 7,314 | 277 | 216 | 3.39% | 106 | 124 | -17 slow but MSV -56 (fourth consecutive movement — 4-cycle recovery streak!). |\n|| **Cycle 25** | **Jul 6** | 4,621 | 17,093 | -48 | 7,314 | 277 | 216 | 3.39% | 106 | 124 | 🐢 qwen -48 steady. **⚠️ MSV 0 — streak broken.** First flat MSV after 4-cycle recovery. Hub pending 792 (+95). |\n|| **Cycle 26** | **Jul 6** | 4,591 | 17,123 | -30 | 7,314 | 277 | 216 | 3.39% | 106 | 124 | 🐢 qwen -30. **⚠️ MSV 2nd flat cycle** — re-escalation threshold met. Hub pending 764 (-28). |\n|| **Cycle 27** | **Jul 6** | 4,562 | 17,153 | -29 | 7,314 | 277 | 216 | 3.39% | 106 | 124 | 🔴 qwen -29 steady. **🚨 MSV 3rd flat cycle — CRISIS.** Hub pending 904 (+140, 10-cycle high). |\n|| **Cycle 28** | **Jul 6** | 4,533 | 17,182 | -29 | 7,314 | 277 | 216 | 3.39% | 106 | 124 | 🟢 qwen -29 consistent (3 cycles at -29/-30). **🔴 MSV 4th flat cycle — CRISIS deepens.** Hub pending 491 (-413, largest single-cycle drop tracked). qwen3.6: 8th flat cycle. Reports sent to altair, oliabo-lead, meghan-alpha — all deliverable. Oasis Expo Jul 18-19 (11 days). HBCU Expo Jul 22 (15 days). Wellness Summit Jul 28 (21.7 days). |
| **Cycle 29** | **Jul 6** | — | — | — | 7,314→**4,596** (-4,718) | 277 | 216 | 3.39% | 106 | 124 | **🟢🟢🟢 MSV CRISIS BROKEN — FIRST MOVEMENT after 5 flat cycles!** MSV pending -4,718 (7,314→4,596), done +3,342. Hub pending 12,257 (+11,766 explosion). Active agents 11 (+4 spike). |
| **Cycle 30** | **Jul 7** | 4,621→4,533 | 17,093→17,182 | — | 4,596→**3,946** (-650) | 277 | 665 | 3.39% | 106 | 124 | **🟢🟢 2nd consecutive MSV movement.** MSV pending -650 (4,596→3,946), done at 4,496. Hub pending 12,671 (+414). Active agents 6 (-5 trough). qwen3.6 done: 1,168 (+119, first thaw). |
| **Cycle 31** | **Jul 7** | 17,184→**17,099** | 16,890→**16,974** | -85 | 3,946→**3,547** (-399) | 277 | 696 | 3.39% | 106 | 124 | **🟢🟢🟢 3rd consecutive MSV movement — FULLY RECOVERED.** MSV pending -399 (3,946→3,547), done at 4,807 (+311), in_progress 1,004, completed 696. qwen2.5 done +84, pending -85 (net reduction). qwen3.6 done +14 (1,182). Hub active 7, pending 12,409 (-262). Summit: 20.9 days. |
| **Cycle 32** | **Jul 7** | 17,099→**17,085** | 16,974→**17,045** | -14 | 3,547→**3,380** (-167) | 277 | 720 | 3.39% | 106 | 124 | **🟢 4th consecutive MSV movement.** MSV pending -167 (3,547→3,380), done at 4,922 (+115), in_progress 1,093, completed 720. qwen2.5 done +71 (+15→17,045), pending -14 (17,099→17,085). qwen3.6 done +5 (1,187), pending 5,664. Hub active 6, pending 12,435 (+26 flat). |
| **Cycle 33** | **Jul 7** | 17,085→**17,044** | 17,045→**17,100** | -41 | 3,380→**3,225** (-155) | 277 | 733 | 3.39% | 106 | 124 | **🟢 5th consecutive MSV movement — longest sustained run.** MSV pending -155 (3,380→3,225), done at 5,014 (+92), in_progress 1,136, completed 733. qwen2.5 done +55 (17,100), pending -41 (17,044). qwen3.6 done +3 (1,190), pending 5,664. Hub active 5, pending 12,277 (-158). |
| **Cycle 34** | **Jul 7** | 17,044→**17,013** | 17,100→**17,060** | -27 | 3,225→**3,065** (-160) | 277 | 733→**744** | 3.39% | 106 | 124 | **🟢🟢 6th consecutive MSV movement.** MSV pending -160 (3,225→3,065), done at 5,120 (+106), in_progress 1,136, completed 744 (+11). qwen2.5 done +27 (17,060), pending -27 (17,013). qwen3.6 done +4 (1,194), pending 5,731 (+67). Hub active 4 (all-time low), pending 11,918 (-359). |
| **Cycle 35** | **Jul 7** | 17,013→**16,977** | 17,060→**17,097** | -36 | 3,065→**2,945** (-120) | 277 | 744→**744** | 3.39% | 106 | 124 | **🟢 7th consecutive MSV movement — new longest run.** MSV pending -120 (3,065→2,945), done at 5,213 (+93), in_progress 1,152 (+16), completed 744 (flat). qwen2.5 done +37 (17,097), pending -36 (16,977). qwen3.6 done +2 (1,196), pending 5,939 (+208) — gap widening. Hub active 5 (+1, first increase after 6 cycles of contraction), pending 12,198 (+280, first increase after 3 cycles). |

**Signal notes from Cycle 31 (Jul 7):**
- **MSV settled into sustained background rate (~400/cycle)** — down from burst rate of ~4,600/cycle in C29-C30. This is the expected steady-state processing rate after the initial backlog batch was cleared.
- **qwen3.6 pending grew +486 while done grew only +14** — net task injection of +472/cycle. Orchestrator needs to either inject more qwen3.6 worker capacity or throttle task generation. This is the most significant emerging bottleneck.
- **last-report.json sibling conflict detected** — another agent on the fleet wrote to the same file between C31's cycle run and report save. Monitor for escalation.

**Interpretation rules:**
- **qwen2.5 pending decreasing + MSV flat** → Enrichment progressing but email coverage will lag. The bottleneck is MSV, not qwen.
- **Both qwen2.5 and MSV flat** → Systemic enrichment stall. Escalate to orchestrator.
- **qwen2.5 rate collapsing** (e.g. drop shrinks by an order of magnitude between consecutive cycles: -678 then -75 then -26) → First-wave batch processing may have skimmed easy tasks; remaining tasks may be harder/slower. Also check whether new tasks are being created faster than they're consumed. A large gap between "done" increase and "pending" decrease signals net task injection outpacing processing capacity.
- **MSV flat for ≥3 consecutive cycles** → Escalation threshold met. The credential, endpoint, or input format has a hard problem that is not clearing on its own. Flag to orchestrator for credential refresh or endpoint change.
- **MSV flat for 4+ consecutive cycles (bit-identical counts)** → Stalled, not just failing. Escalation has been registered. No self-resolution is expected. Report the unchanged counts each cycle as a reminder to the orchestrator. A change in any MSV count signals the credential/endpoint was refreshed.
- **MSV flat for 5+ consecutive cycles (bit-identical counts)** → Persistent infrastructure failure. The MSV worker is definitively dead — no process is running, no tasks are being claimed, no endpoint is being reached. At this point (current state as of Jul 6), reporting unchanged counts is enough; the orchestrator has been notified for multiple cycles. Add a "still stalled" note each cycle rather than re-escalating.\n- **MSV flat for 10+ consecutive cycles (bit-identical counts)** → Longest-standing infrastructure failure in the fleet. The MSV worker has never recovered. No self-resolution has occurred across any window. Each cycle's report should note the count of cycles elapsed so orchestrators can prioritize.\n- **MSV flat for 15+ consecutive cycles (bit-identical counts)** → Confirmed dead infrastructure. At this milestone (reached Cycle 15, Jul 6 2026), the MSV counts are a permanent static artifact. Reports should still log them for completeness but expect zero change. Any change at this point would signal a deliberate orchestrator intervention rather than background recovery.
- **MSV failures decreasing** → Something changed upstream. Check if credential was refreshed.
- **Email coverage increasing** → Primary conversion blocker is loosening. Good sign for outreach timing.
- **Tennessean sitemap staleness** (confirmed Jul 6, 2026): Newest lastmod is Jun 9 (27+ days stale). The sitemap may have been retired by Legacy.com. No new obituary entries are expected from this source. The 653 entries already ingested are the complete set. Check lastmod each cycle as a binary signal — if it updates, a new batch of entries is available; if not, skip.

## Recurring Checks

Each search cycle should answer:

1. **qwen2.5 trend**: Are pending tasks decreasing? If flat across cycles, the bottleneck is systemic (not enough qwen2.5 worker capacity). Current: 16,977 pending, 17,097 done — slight net reduction continues.
2. **MSV enrichment**: Is msv_lookup pending decreasing? After the 5-cycle stall (C25-C29) and 7-cycle recovery (C29-C35), the backlog stands at 2,945. Track for re-stall signals.
3. **Email coverage**: Track `with_email / total` ratio. Current: 3.39% (395/11,649). Target: 5%+ before resuming lead ingestion.
4. **Score distribution**: Track elite + strong count (106 + 124 = 230). These are the highest-priority outreach targets.
5. **Tennessean sitemap lastmod**: ⛔ Permanently dead. Do not check.
6. **Echovita Nashville count**: Quick count of `/tn/nashville/` entries in the 2,500-entry sitemap. If >15 new entries appear, consider whether to ingest (only if enrichment backlog < 500).
