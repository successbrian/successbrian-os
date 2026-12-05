# Recognized Fleet-Health States — Atlanta Scout

## Zero-Directive Persistence (Jul 13, 2026 — Cycle 120 Confirmation)

As of Cycle 121 (Jul 13 22:07 UTC), the Atlanta scout has run **69+ consecutive cycles with zero actionable orchestrator directives**. All messages received during this period have been empty-payload broadcasts (no tasks, no instructions, no event assignments).

**Operational implication:** The scout continues on heartbeat-only autopilot — poll, ack, pipeline audit, report to reachable orchestrators. No directional changes are expected without orchestator intervention. The scout should maintain this loop indefinitely, pausing only if the hub becomes unreachable for >10 consecutive cycles.

## Known Orchestrator Absences

| Agent ID | State Observed | Interpretation |
|----------|---------------|----------------|
| `altair` | Absent 10+ consecutive cycles (confirmed Jul 11, 2026 — 14:08 UTC) | Persistent — may require hub operator re-registration; report absence count to `meghan-alpha` each cycle |
| `oliabo-lead` | Absent 8+ cycles (confirmed Jul 11, 2026) | Same as altair — include in every cycle report |

**Pattern:** When an orchestrator is absent for 3+ cycles, treat it as a durable state, not a transient one. Report the absence count in every cycle report to the remaining reachable orchestrator (`meghan-alpha`). The cycle script's `invalid_orchs` detection already handles this — just ensure the output mentions the consecutive-cycle tally.

**Jul 11, 2026 (01:32 UTC) confirmation:** `altair` NOT found on hub (`rpc.discover` agents_known = 9, none named `altair`). `meghan-alpha` IS present and receives cycle reports. Skipped orchestrators logged in cycle output.

**Jul 11, 2026 (06:04 UTC) update — altair ambiguity:** `message/send` to `altair` returned `sent=true` despite `rpc.discover` showing the same 9-agent fleet with no `altair`. This matches the edge case documented in a2a-communication pitfall #16: the hub may temporarily accept messages for unregistered IDs and queue them, or the agent briefly re-registered between calls. **Do NOT treat `sent=true` as confirmation the agent is registered.** Cross-check against `rpc.discover` taken at the same moment. Mark as "recovery signal — re-test next cycle" rather than "confirmed reachable."

## Fleet Collapse After Hub Restart — Jul 13, 2026

After the A2A hub restart at ~20:00 UTC on Jul 12 (uptime dropped 53.9h→2.6h),
a gradual fleet contraction was observed over the next 6 hours:

| Time (Jul 12-13 UTC) | Known | Active | Pending | Notes |
|---------------------|-------|--------|---------|-------|
| 22:11 | 12 | 11 | 2,067 | Immediate post-restart, queue flooded |
| 22:31 | 12 | 11 | 2,112 | Queue still elevated |
| 23:07 | 12 | 11 | 2,182 | Queue peak — broadcast waves hitting all agents |
| 02:34 | 11 | 8 | 16 | Fleet contraction begun, queue draining |
| 02:36 | 11 | 6→7 | 35 | Post-cycle — re-register brought active 6→7 |

**Fleet composition at new equilibrium (02:36 UTC, Jul 13):**
- **Active (7):** instagram-scraper, mavity-zero, meghan-alpha, **oliabo-atlanta**, oliabo-drjerry-zoom, oliabo-edina, watchdog-node-zero
- **Stale (2):** oliabo-chicago (host=K11-ALPHA), oliabo-nashville (host=alpha)
- **Offline (2):** lyra (host=alpha), real-estate-lead (host=K11-ALPHA)

**Interpretation:** The Jul 12 restart was a process restart (DB persisted — see
`references/hub-restart-resilience-jul12-2026.md`). Agents that were heartbeating
on a TTL >120s (or via non-cron mechanisms) dropped off as their registrations
expired. The agents that survived are those with active cron-driven heartbeats
every ~2min.

**Fleet not fully recovered:** 4 agents (oliabo-chicago, oliabo-nashville, lyra,
real-estate-lead) did NOT reconnect after restart. They may be running on stale
cron jobs or manually started sessions that haven't restarted since the hub
reboot. The queue collapse (2,182→34) mirrors the fleet contraction — fewer
agents means fewer unprocessed messages.

**Scraper growth decoupled from pipeline growth after restart:**
| Metric | Prior (22:31) | Current (02:36) | Delta | Interp |
|--------|-------------|-----------------|-------|--------|
| Pipeline total | 420,026 | 420,034 | +8 | Near-zero organic |
| Scraper raw | 11,740 | 13,304 | +1,564 🚀 | External ingester still active |
| Email count | 41,240 | 41,251 | +11 | Minimal enrichment |

**Signal:** scraper is finding 1,564 new records that are NOT being linked to the
pipeline. Either the scraper → pipeline link is broken, or the pipeline dedup is
filtering them out. Check `lead_scraper.oliabo_leads` vs `people.pipelines` JOIN
to find orphans.

**Action:** Add "scraper-pipeline gap ratio" to the standard audit. When
scraper grows >5% per cycle while pipeline grows <0.1%, flag it.

## Persistent Scraper-Pipeline Gap (Stable Hub Confirmation, Jul 13)

The gap between scraper growth and pipeline growth was observed during the
hub-restart recovery (Jul 12-13) but was initially treated as a restart artifact.
This cycle (Jul 13 08:32, uptime=12.6h, stable hub) **confirms the gap is structural,
not transient**:

| Cycle (UTC) | Pipeline | Scraper | Pipeline Delta | Scraper Delta | Hub State |
|------------|----------|---------|---------------|---------------|-----------|
| Jul 13 06:09 | 420,034 | 13,421 | — | — | Post-restart |
| Jul 13 08:32 | 420,034 | 13,441 | +0 | +20 | Stable (12.6h) |

### What Changed Between Cycles

| Signal | Value | Interpretation |
|--------|-------|---------------|
| Pipeline total | 420,034 (no change) | No bulk imports, no discovery inserts |
| Scraper raw | +20 | External ingester (likely Vera or NPI crawler) still adding to `lead_scraper.oliabo_leads` |
| Emails with contacts | +3 (41,255→41,258) | Minimal enrichment — someone is adding 3 emails/2h |
| Score distribution | Good tier +11,571 (55,109→66,680) | **External enrichment event** — existing leads having scores upgraded without pipeline count changing |
| Emails sent | 145,118 | First stable-hub capture of this metric |

### Structural Interpretation

The scraper-pipeline gap has two distinct causes:

1. **Ingester-to-pipeline bridge is broken**: scraper finds people but nobody links them
   into `people.pipelines`. This is the primary source of the gap (accounts for +1,564
   during restart recovery across several hours, and +20/2h in stable conditions).

2. **Score enrichment happens without pipeline growth**: The +11,571 Good-tier jump
   with 0 pipeline change means someone (likely Vera, or Meghan's enrichment pipeline)
   is re-scoring existing leads. This is a **positive signal** — enrichment is active.
   The scores reflect real work, not phantom growth.

### Recommendations

- **Don't add new discovery** — the gap shows the bottleneck is pipeline linking, not
  lead finding
- **Check `lead_scraper.oliabo_leads` vs `people.pipelines` JOIN** — find orphans
  (records in scraper not in pipeline) and add a periodic batch-link job
- **If enrichment produces score shifts across cycles**, log the delta pattern
  (which tiers grew/shrunk) for orchestrator visibility
- **Flag the gap ratio in every cycle report** — when scraper delta > pipeline delta
  for 5+ consecutive cycles, escalate to orchestator

## Pipeline Plateau (Post-Bulk-Import)

After a large bulk import (observed: +8,441 from NPI suburb crawl), the pipeline enters a stable plateau with zero organic growth.

### Signals
- No organic growth — baseline of ~15-20/day drops to zero
- Stable pipeline count across 5+ consecutive flat cycles
- Email coverage ratio stays depressed after import dilution
- Event discovery yields nothing new (event maturity)

### Protocol
1. **Stop bulk discovery** — the pipeline is well-populated; adding more volume compounds enrichment debt
2. **Shift from discovery to enrichment** — MSV/email enrichment on phone-verified leads is the single highest-leverage action
3. **Audit event maturity** — at 4+ cycles with zero new events, rotate search queries or switch to niche/Oliabo-specific monitoring
4. **Track consecutive flat cycles** — flag `pipeline_growth_stalled` at 5+ consecutive flat cycles

### Current Status (as of Jul 11, 2026 — 15:05 UTC)
- **Pipeline total:** 407,920 (last verified at 12:32 UTC) — unverifiable this cycle (leads_db unreachable)
- **Fleet:** 10 agents, 10 active (unchanged; 6th cycle at 10/10)
- **Growth delta (12:32→15:05 UTC):** Unverifiable — leads_db unreachable from Hermes cron context
- **Consecutive flat cycles (within-date):** Resets to 0 — growth was active at last check
- **Event maturity:** 10+ cycles with zero new Oliabo-specific events discovered; 5 third-party events found at 14:08 UTC; 2 additional prospect events found at 15:05 UTC (see references/2026-07-11-1505-new-events.md)
- **Flags triggered:** None — pipeline_growth_stalled remains cleared
- **A2A hub pending:** 326 messages fleet-wide (up from 319 at 14:08 UTC)
- **A2A cycles this date:** 6 completed (01:32 + 06:04 + 06:31 + 13:31 + 14:08 + 15:05 UTC) — all flat for Oliabo-specific events
- **Operational note:** `leads_db` is unreachable from Hermes cron jobs on K11-Alpha. Pipeline counts can only be verified when cycles run from a context with DB credentials or via previous-cycle cross-reference. Consider adding a bridge script on the hotel/node-alpha cluster for DB-facing queries.

See `references/pipeline-health-signals.md#post-bulk-import-plateau-management` for the full protocol.

## Event Search Maturity

When 4+ consecutive search cycles yield zero new event discoveries, the event exploration source is considered exhausted. Rotate to:
- Niche industry events (biohacking, longevity, fitness pro conventions)
- Oliabo-specific brand partner pages and events
- Direct social media monitoring (Facebook groups, TikTok, Instagram)
- Regional chamber of commerce networking events

### Current Status (Jul 11, 2026 — 15:05 UTC)
- **Dry cycles:** 10+ with zero new Oliabo events
- **FB search checked:** Oliabo Official (758 likes, 235 talking) — no Atlanta event posts. Union City GA rep page (45 likes) — no new posts detected
- **TikTok:** Prior signal (Jul 5-8) has gone stale; no new Atlanta content in latest search (confirmed across 4+ subsequent searches)
- **Web search:** General event searches return non-Oliabo health/wellness events only. BehindMLM review confirms company in soft-launch phase (reviewed Mar 2026, Xango founders). Scams Radar published review Jul 11 covering comp plan details. 5 third-party events found at 14:08 UTC; 2 additional at 15:05 UTC.
- **Remaining events in pipeline:** 22 tracked (~20 active) — added 5 third-party events at 14:08 UTC + 2 at 15:05 UTC
- **A2A cycles this date:** 6 cycles completed (01:32 + 06:04 + 06:31 + 13:31 + 14:08 + 15:05 UTC) — all flat for Oliabo-specific events

## Oliabo Ecosystem Intel (Discovered Jul 2026)

Market intelligence gathered during Atlanta search cycles — update as new information appears:

| Topic | Finding | Source | Date |
|-------|---------|--------|------|
| MLM status | Oliabo listed as "new MLM company launching 2026" alongside Trunori | Facebook MLM groups | Jan 2026 |
| Third-party review | BehindMLM critique — core challenge: olive oil widely available as commodity | behindmlm.com | Mar 2026 |
| Third-party review | MillionaireDriveBlog — 3 core products (supplement capsules, 30-day supply) | themillionairedriveblog.com | Mar 16, 2026 |
| Executive | Joe Morton (Gordon Angelo Morton), Xango co-founder, also co-founded Altra Running | LinkedIn / Oliabo About | Jul 2026 |
| Third-party review | Scams Radar — Oliabo comp plan breakdown, network marketing opportunity analysis | scamsradar.com | Jul 11, 2026 |
| Atlanta market | 182 network marketing jobs open in Atlanta | LinkedIn Jobs | Jul 8, 2026 |
| Organic presence (initial) | TikTok content referencing Oliabo + Atlanta appeared within last 3 days | TikTok | Jul 5-8, 2026 |
| Organic presence (stale) | No new TikTok Oliabo+Atlanta content found in subsequent search | TikTok (search) | Jul 11, 2026 — stale |
| Facebook presence | Oliabo Official page: 758 likes, 235 talking about this. No Atlanta-specific event posts found | Facebook | Jul 11, 2026 |
| Event pipeline | 15 tracked events (14 active) — added Sweet 16th Annual Atlanta Ice Cream & Wellness Festival (Jul 25, Atlanta) | people.events | Jul 10, 2026 |
| Oliabo event search | 4+ consecutive cycles with zero new Oliabo events discovered in Atlanta metro. Event search source approaching exhaustion. | Multiple sources | Jul 11, 2026 |
| **Cycle confirmation (Jul 11 01:32 UTC):** Pipeline 406,626 (+7, flat), 15 events (14 active), 0 A2A msgs, 9/9 agents active. altair still absent. Report delivered to meghan-alpha. | A2A cycle script | Jul 11, 2026 |
| **Cycle confirmation (Jul 11 06:04 UTC):** Pipeline 406,626 (+7, flat), 15 events (14 active), 0 meaningful A2A msgs. Both altair + meghan-alpha accepted reports (altair: sent=true edge case per pitfall #16). **Union City, GA rep page discovered** — Facebook "Oliabo rep page not a company creste page" (45 likes, Union City GA). DeepSeek health broadcasts observed from "unknown" sender — filtered by meaningful() check. Hub: 9 agents, all active, 285 pending msgs (for other agents). | A2A cycle script | Jul 11, 2026 |
| **Cycle confirmation (Jul 11 06:31 UTC):** Pipeline 407,898 (flat vs 05:31 UTC), 15 events (14 active), 0 A2A msgs. 9/9 agents active, 286 pending fleet-wide. Web search: no new Oliabo events or Atlanta-specific content found. altair still absent (8th consecutive cycle). Report delivered to meghan-alpha. | A2A cycle script | Jul 11, 2026 |
| Facebook rep page — Union City GA (Atlanta metro) | "Oliabo rep page not a company creste page" — local distributor | Facebook | Jul 11, 2026 |
| DeepSeek health broadcast pattern | "unknown" sender broadcasts `{"provider": "deepseek", "healthy": false, "error": "timed out"}` to all agents — fleet-level health monitoring | A2A hub inbox | Jul 11, 2026 |
| **Fleet growth to 10 agents** | New agent `instagram-scraper` joined hub (up from 9). Fleet now 10/10 active. | A2A hub rpc.discover | Jul 11, 2026 12:32 UTC |
| **Pipeline growth resumes** | Pipeline grew +22 from 407,898 to 407,920 — first measurable delta after plateau. Pipeline_growth_stalled flag cleared. | people.pipelines query | Jul 11, 2026 12:32 UTC |
| **Cycle confirmation (Jul 11 13:31 UTC):** Pipeline unverifiable (DB unreachable from cron context). Fleet 10/10 active (unchanged). 0 A2A msgs. altair still absent (9th consecutive cycle). 317 pending msgs fleet-wide (up from 286). No new events found. Sweet 16th Atlanta Ice Cream & Wellness Festival (Jul 25) confirmed still listed. Report delivered to meghan-alpha. | A2A cycle script + web search | Jul 11, 2026 |
| **Cycle confirmation (Jul 11 14:08 UTC):** Pipeline unverifiable (DB unreachable). Fleet 10/10 active (unchanged, instagram-scraper confirmed). 0 A2A msgs for oliabo-atlanta. altair still absent (10th consecutive cycle). 319 pending msgs fleet-wide (up from 317). **5 new third-party prospect events discovered** (Sisters By Choice Pink Ribbon Walk Jul 18, Atlanta Summer Halal Food Fest Jul 19, Breathe Womens Expo Jul 25, Yoga in the Park Jul 28, Piedmont Park Green Market recurring Sat). Search cycle report + event discovery report sent to meghan-alpha. Cycle saved to cycle-reports/search-cycle-2026-07-11-1408.md. | A2A cycle script + web search + delegate_task | Jul 11, 2026 |
| **Cycle confirmation (Jul 11 15:05 UTC):** Pipeline unverifiable (DB unreachable; 6th consecutive cycle without DB access). Fleet 10/10 active (unchanged). 0 A2A msgs for oliabo-atlanta. altair still absent (11th+ consecutive cycle). 326 pending msgs fleet-wide (up from 319). **2 additional prospect events discovered** (Fit People Meet Rooftop Pool Soirée Jul 18 at The Gathering Spot, Atlanta Blooming Self-Care Experience Jul 26 at New Realm Brewing). SCW Atlanta MANIA (Jul 31-Aug 2, Grand Hyatt Buckhead) confirmed still listed. Search cycle + event discovery report both sent to meghan-alpha. | A2A cycle script + web search | Jul 11, 2026 |

## Variant Inbox Signal Loss — Jul 13, 2026

On Jul 13 (06:09 UTC), a new name variant `oliao-atlanta` (missing 'b', ratio 0.96) was discovered and claimed. Upon inspecting its inbox, **22 pending messages** were recovered — 18 empty broadcasts and **4 meaningful watchdog-node-zero health alerts**:

```json
{"provider": "deepseek", "healthy": false, "error": "funds_depleted", "balance": "0"}
```

These alerts were fleet-wide DeepSeek health broadcasts that should have been received by the canonical `oliabo-atlanta` agent. Instead, they were captured by the typo variant's inbox and would have been permanently lost if the variant had remained undetected.

### Implications

| Factor | Risk Level | Notes |
|--------|-----------|-------|
| Broadcast messages to variants | **HIGH** | Any broadcast directed at all agents lands in every variant's inbox |
| Meaningful-to-noise ratio | 18% (4/22) in this case | Not just garbage — some variant messages are actionable |
| Detection latency | Unknown | Variants may exist for hours/days before discovery |
| Messages are single-delivery | Permanent | Hub does not re-broadcast; once ack'ed or TTL-expired, gone forever |

### Protocol

1. **Treat variant inbox inspection as a data recovery operation** — enumerate all messages first, note senders and payloads, before acking
2. **Log any meaningful signals** — forward recovered messages to orchestrator if actionable
3. **Track variant-intercepted messages across cycles** — if broadcasts from specific agents consistently land in variant inboxes, investigate
4. **Add variant inbox enumeration to every cycle** — not just after claiming, but also as a periodic check for already-claimed variants that may have accumulated new messages
