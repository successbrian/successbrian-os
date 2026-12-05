---
name: hardware-infrastructure
description: Track physical hardware builds, assembly, spec integrity.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hardware Infrastructure Tracking

Every data point has ONE canonical source. No duplicates with conflicting values.

## Source-of-Truth Principle (NON-NEGOTIABLE)

**Every data point has exactly ONE authoritative location.** Same spec in 3 places = 1 canonical, others reference it. Brian: "one source of truth for every data point."

Violations: spec documented differently in build plan vs rack slot vs component tracking; empty spec_json; part quantities in 3 places with 3 numbers.

**Before reporting hardware status**: verify canonical source. Never trust a number just because you found it.

## Spec Verification Protocol

1. **Verify DIMM slot count with user** — X79 Chinese ATX = 4 slots (user-verified), X9DR3-F = 8 slots. Same class, different RAM capacity.
2. **Confirm RAM max with user** — some boards exceed user-confirmed specs
3. **Cross-check rack_slots notes vs build_instances spec_json** — must match
4. **Cross-check build plan vs component tracking** — quantities reconcile
5. **Document canonical source** for each field
6. **Check ALL hardware tracking tables when discrepancies appear** — build_templates, build_plans, build_instances, rack_slots, component_tracking, board_lifecycle may each have DIFFERENT levels of completeness. The most COMPLETE source (including networking/cabling) is usually authoritative. If one has specs and another doesn't, the one WITH networking/complete spec wins until Brian confirms otherwise. Verified Sep 19 2026: build_template 1 had 2.5GbE NICs; x79_cluster_build_plan had NO networking.
7. **Build templates ≠ build plans** — `build_templates` (ecosystem_central.public) are COMPLETE BOMs with networking, PSU, cabling. `x79_cluster_build_plan` is a simplified tracking table. When both exist, template is the design spec, build plan is the cost tracker. Don't assume they match.

## Pitfalls

### DIMM Slot Assumption Trap
**NEVER assume DIMM slots from board model.** X79 Chinese ATX = 4 DIMM slots (user-verified). X9DR3-F = 8. Both "X79-class" — radically different RAM capacity. Always confirm with user.

### Build Template vs Build Plan Discrepancy
**Templates have MORE than build plans.** `build_templates` include networking, cabling, and complete BOMs. `x79_cluster_build_plan` is a simplified tracker missing network components. When they disagree: template is the design intent, build plan is the cost tracker. Until Brian confirms which to follow, assume BOTH are needed and check both. Verified Sep 19 2026: build_template 1 for X79 had 2.5GbE Intel i226-V NICs (8x); x79_cluster_build_plan had zero networking listed. The missing NICs are a CRITICAL gap — without them the X79 nodes can't network to Node Echo.

### Empty Schema ≠ System Working
Table with columns but zero rows is NOT operational. Verify: build_instances have non-empty spec_json, rack_slots occupied counts match physical reality, component_tracking reconciles with build plans.

### Rack Reservation ≠ Occupancy
rack_slots reserved=True does NOT increment rack_capacity_view occupied_u.

## Canonical Sources

| Data Point | Source | Mirrors |
|------------|--------|---------|
| Physical location | rack_slots.notes | build_instances.notes |
| Build status | build_instances.status+build_stage | rack_slots.status |
| Part counts | build_component_tracking | x79_cluster_build_plan |
| Board specs | build_instances.spec_json | rack_slots.notes |

## Assembly Pipeline

`parts_ordered → parts_received → assembly_started → testing_started → deployed → rack_placed → active`

Stages stuck >7 days alert Brian.

## Part Sourcing

1. Check build_component_tracking owned/sourced counts
2. Cross-reference x79_cluster_build_plan remaining needs
3. Verify prices via price_check.py or DealsDesk — NEVER memory
4. Source in batches
5. Update component_tracking on arrival

## Node-Ready Spec

Assembled+racked: build_instance with spec_json (cpu,gpu,ram,storage,network), rack_slot, status: deployed/active, assigned_workload, machine_networking entry.

See `references/x79-node-specs.md` for current board-specific specs (Nodes 1-4 vs 5-8).
