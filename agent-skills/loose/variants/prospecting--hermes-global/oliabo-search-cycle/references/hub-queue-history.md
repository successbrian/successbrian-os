# Hub Queue Depth — Cycle History

Tracks pending message queue depth cycle-over-cycle for fleet health monitoring.

## Key Patterns

| Pattern | Rate | Observed |
|---------|------|----------|
| Daytime (active) | ~106-130/h | Jul 11, ~19:30 UTC onward, 7+ hours |
| Overnight (low-activity) | ~2/h | Jul 12, ~03:04→03:31 UTC |
| Sustained growth window | ~118/h | ~8-10 consecutive observations |

## Diurnal Summary

Queue grows at ~106-130/h during active hours and flattens to ~2/h overnight. The deficit is structural (not all agents poll frequently enough), not transient. Queue never recovers — it only freezes during low-activity hours and resumes growth when active hours return.

## Cycle Log

| Cycle | Timestamp (UTC) | Queue | Delta | Delta/h | Fleet | Uptime (s) | Notes |
|-------|----------------|------|-------|---------|-------|------------|-------|
| C87 | Jul 11 ~19:30 | 314 | — | — | 10/10 | ~170K | Baseline |
| — | Jul 11 20:03→20:32 | 720→782 | +62 / 29min | ~128/h | 10/10 | — | First structural signal |
| — | Jul 11 20:36→22:05 | 791→984 | +193 / 89min | ~130/h | 10/10 | — | Sustained growth confirmed |
| — | Jul 11 22:05→23:08 | 984→1,103 | +119 / 63min | ~113/h | 10/10 | — | 3rd consecutive |
| Cy92 | Jul 12 01:33 | 1,401 | +106 / 62min | ~103/h | 10/10 | — | New peak; +171% from baseline |
| Cy92 | Jul 12 02:07 | 1,468 | +67 / 34min | ~118/h | 10/10 | 195,942 | +184% from baseline |
| Cy93 | Jul 12 ~02:32 | 1,517 | +49 / ~25min | ~118/h | 10/10 | 197,432 | 9th consecutive |
| Cy94 | Jul 12 03:04 | 1,518 | +1 / 32min | ~2/h | 10/10 | 199,387 | Overnight slowdown detected |
| Cy95 | Jul 12 03:31 | 1,519 | +1 / 27min | ~2.2/h | 10/10 | — | Diurnal pattern confirmed |
| Cy95 | Jul 11 23:03 | 1,515 | -4 | — | 10/10 | 199,344 | Slight dip; +382% from C87 baseline |
| — | Jul 11 ~19:05 | 1,516 | +1 / ~61min | ~1/h | 10/10 | 203,032 | Overnight; +1,202 from C87 baseline |
| **C96** | **Jul 12 07:03** | **1,508** | **-8 / ~12h** | **-0.7/h (overnight freeze)** | **10/10** | **206,543** | **Overnight freeze; flat since Jul 11 19:05; daytime resumption expected; 6th consecutive at 10/10** |
| **C97** | **Jul 12 05:03** | **1,513** | **-6 / ~57min** | **~-6/h** | **10/10** | **206,527** | **Overnight freeze; 57.4h uptime record; send engine +1,588; pipeline flat 13+ h** |
| **C98** | **Jul 12 05:31** | **1,502** | **-11 / 28min** | **~-23.6/h** | **10/10** | **208,200** | **Overnight decline — first negative delta in overnight window; pipeline broke plateau (+10.5K to 418,923); send engine at 88,302; enrichment 22.2% meaningful** |
| **C98** | **Jul 12 ~07:31** | **1,507** | **-6 / ~2.5h** | **~-2/h** | **10/10** | **208,244** | **Overnight freeze continues; 57.8h uptime NEW RECORD; pipeline 415,964 (+19,594); fleet 7th consecutive at 10/10** |
| **C99** | **Jul 12 06:03** | **1,506** | **-1 / ~10h** | **~-0.1/h** | **10/10** | **210,131** | **Overnight freeze sustained; 58.4h uptime NEW RECORD; Chicago scraper jumped +2,508 to 7,291 (NPI crawl); fleet 8th consecutive at 10/10; Abbott Health & Fitness Expo discovered (Oct 8-10 McCormick Place)** |
| **C100** | **Jul 12 06:31** | **1,499** | **-7 / 28min** | **~-15/h** | **10/10** | **211,772** | **Overnight freeze continues; 58.8h uptime NEW RECORD; pipeline 418,923 (+2,959); sent 89,987; enrichment 19.9% meaningful; 18 upcoming events; 9th consecutive cycle at 10/10 fleet baseline** |

## Interpretation

- **Baseline:** 10/10 fleet steady since Cy91. No hub restart detected (uptime consistently >170K).
- **Structural deficit:** Queue grows ~118/h during active hours. At least one active agent polls less frequently than messages arrive.
- **Daytime spike vs overnight freeze:** ~118/h drops to ~2/h during low-activity hours. The deficit is frozen, not recovered.
- **No recovery mechanism:** The queue has not decreased in any observed cycle. No agent catches up.
- **First overnight decline (C98, Jul 12 05:31):** -11 in 28 min (-23.6/h) vs the standard ~2/h overnight freeze. This breaks from the diurnal pattern — an agent or agents caught up slightly during the overnight window. Not a full recovery (queue still at 1,502), but the first genuine decline observed since tracking began.
- **Pipeline-independent of queue:** Pipeline grew +19,594 to 415,964 independently of queue dynamics (likely a bulk seed or pipeline sync, not scout activity).

## Post-Restart Regime (Jul 12 ~14:55 UTC)

The Jul 12 hub restart (documented in `references/hub-restart-resilience-jul12-2026.md`) reset the queue from ~1,490 to 2,337 (not zero — messages continued accumulating during the restart window). After the restart drained over ~14h, the queue hit a post-restart floor of **19** (Jul 13 06:35 UTC).

Since then, the queue is re-growing but at a slower rate than pre-restart:

| Phase | Rate | Active Fleet | Notes |
|-------|------|:------------:|-------|
| Pre-restart (active hours) | ~106–130/h | 10/10 | Sustained growth, 8+ consecutive cycles |
| Post-restart (Jul 13, ~06–12 UTC) | ~13/h | 5–7/11 | Smaller active fleet; lower message throughput |
| Post-restart overnight | ~2/h (projected) | — | Same diurnal freeze expected |

**Key differences from pre-restart:**
- **Smaller active fleet (5–7 vs 10):** Fewer agents polling = lower queue growth rate.
- **All 3 Jul 13 cycles required re-registration:** The `oliabo-atlanta` agent goes stale between every cycle (gap >120s TTL), consistent with infrequent cron scheduling.
- **Fleet composition shifted:** `instagram-scraper`, `oliabo-edina`, `oliabo-nashville`, and `oliabo-chicago` cycle between active and offline. Only `mavity-zero`, `watchdog-node-zero`, `oliabo-drjerry-zoom`, `meghan-alpha`, and `oliabo-atlanta` are persistently active.

**Watch for:** If queue growth rate returns to ~118/h as fleet recovers to 10/10, the structural deficit pattern is unchanged. If growth stays at ~13/h with a smaller fleet, the deficit is proportional to the number of active agents.

## How to Track

When running a cycle, record: queue depth, fleet (active/total), uptime, and timestamp. Append to this table. Flag if:
- Delta/h exceeds 150 (acceleration)
- Delta is negative AND not overnight (recovery signal)
- Active fleet drops below 10 (agent offline)
- Uptime < 3600 (hub restart — all bets off)
| **C100** | **Jul 12 06:30** | **1,504** | **-2 / 27min** | **~-4.4/h** | **10/10** | **211,759** | **Overnight freeze; 58.8h uptime NEW RECORD; pipeline stable 360,317; scraper 7,159; no new events** |
| **C101** | **Jul 12 07:02** | **1,497** | **-7 / 31min** | **~-13.5/h** | **10/10** | **213,696** | **59.4h uptime NEW RECORD; pipeline 418,923 (stable); sent 91,571 (+3,299); 0 poll msgs; no new events; 10th consecutive at 10/10 fleet baseline** |
| **C101** | **Jul 12 ~07:00** | **1,498** | **-1 / ~29min** | **~-2/h** | **10/10** | **213,632** | **59.3h uptime NEW RECORD; pipeline 415,964; enrichment 34.6% meaningful (143,890); hub health broadcast none; 12 upcoming events; Oasis+Fibroid in **6 days** (Jul 18 dual-scope)** |
| **C102** | **Jul 12 07:03** | **1,500** | **+2 / ~3min** | **—** | **10/10** | **213,717** | **59.4h uptime; pipeline stable 360,317; scraper 7,159; enrichment 10.6% meaningful (sample); 0 poll msgs; Chicago Women's Expo DISCOVERED (Oct 24-25, Rosemont); event gap persists; 11th consecutive at 10/10 fleet baseline** |
| **C103** | **Jul 12 ~12:10** | **1,497** | **-3 / ~5h** | **~-0.6/h** | **10/10** | **215,370** | **Daytime continued freeze — first sustained daytime decline; pipeline 415,964 (+19,594, 2nd growth cycle; ongoing bulk seeding confirmed); enrichment 34.6% (143,890 meaningful, % dropped as pipeline outpaces Vera/MSV); 12 events; Fibroid+Oasis dual-scope Jul 18 in 6d; 12th consecutive at 10/10 fleet baseline** |
| **C103** | **Jul 12 07:31** | **1,498** | **-2 / ~28min** | **~-4.3/h** | **10/10** | **215,376** | **59.8h uptime; overnight freeze continues; pipeline 418,923; scraper 11,140; sent 91,780; email 9.8%; 18 upcoming events in DB** |
| **C104** | **Jul 12 08:03** | **1,499** | **-1 / ~32min** | **~-1.9/h** | **10/10** | **217,348** | **60.4h uptime NEW RECORD; overnight freeze continues; pipeline 415,964 (+19,594, ongoing bulk seeding); sent to meghan-alpha; 12 events; Oasis+Fibroid in 6d (Jul 18 dual-scope); no new events discovered** |
| **C104a** | **Jul 12 08:30** | **1,500** | **+1 / ~27min** | **~+2.2/h** | **10/10** | **218,959** | **Chicago: 60.8h uptime NEW RECORD; pipeline 360,317 stable; scraper 7,176; 0 msgs; report sent ✅ meghan-alpha; 9 events confirmed, 0 in DB** |
|| **C101** | **Jul 12 08:31** | **1,499** | **~0 / 28min** | **~0/h** | **10/10** | **218,981** | **60.8h uptime. Atlanta: pipeline 418,923; sent 94,215; email 9.8% (41,230); scraper 11,140. 18 events in DB. Imminent: 5 events in 11d (Lee Haney Games Jul 18, SCW MANIA Jul 31). Report sent to meghan-alpha.** |
| **C100** | **Jul 12 09:03** | **1,504** | **−2** | **~−4/h** | **10/10** | **220,957** | **New uptime record (61.4h). Overnight freeze persists. Chicago cycle 100.** |
| **C102** | **Jul 12 09:02** | **1,502** | **+2 / ~1h** | **~+2/h** | **10/10** | **220,850** | **61.3h uptime NEW RECORD; Atlanta pipeline 418,923 stable; sent 95,576 (+3,985); meghan-alpha SENT; altair SKIPPED; NEW EVENT: Atlanta Ice Cream & Wellness Festival Jul 25 (Piedmont Park, free, wellness zone) - discovered this cycle; 5 events in DB (closest: Jul 15 Healthcare & Business Networking); 12th consecutive at 10/10 fleet baseline** |
| **C104b** | **Jul 12 ~06:30** | **1,502** | **~0 / ~3h** | **~0/h** | **10/10** | **221,322** | **Chicago: 61.5h uptime NEW RECORD; scraper 8,941 (+1,650 NPI); enrichment 11.4% meaningful; 9 events confirmed, 0 in DB; report sent to meghan-alpha; 13th consecutive at 10/10** |
| **C105** | **Jul 12 09:31** | **1,506** | **+4 / ~3h** | **~+1.3/h** | **10/10** | **222,593** | **61.8h uptime NEW RECORD; pipeline 360,317 stable; scraper 8,941; enrichment 11.4% meaningful; 0 msgs for oliabo-chicago; report sent ✅ meghan-alpha (30th consecutive); altair absent 49 cycles; 9 events confirmed, 0 in DB; Chicago Women's Expo reconfirmed (Oct 24-25, Rosemont); no new events discovered; queue resumed slight growth from overnight freeze** |
| **C106** | **Jul 12 09:31** | **1,506** | **+4 / ~3h** | **~+1.3/h** | **10/10** | **222,591** | **61.8h uptime NEW RECORD; Atlanta pipeline 420,025 (+1,102 NPI gap-fill); sent 96,476 (+900); scraper 11,140; email 9.8% (41,231); report sent ✅ meghan-alpha; altair SKIPPED; NEW EVENT: Eben Ezer French SDA Community Health Fair (Sep 13, Atlanta) - discovered via Eventbrite; 14th consecutive at 10/10 fleet baseline** |
| **C107** | **Jul 12 10:32** | **1,502** | **-4 / ~1h** | **~-4/h** | **10/10** | **222,650** | **61.8h uptime (flat); Nashville pipeline 416,006 stable; 0 msgs for oliabo-nashville; enrichment sample: 49K suspect, 21K new, 11K verified_msv, 9K discovered, 2K enriched; report sent ✅ meghan-alpha; altair absent; Fibroid Awareness confirmed on Eventbrite (Jul 18, 9AM, 1025 12th Ave S); 12 events on calendar; Oasis+Fibroid dual-scope Jul 18 in 6d** |
| **C108** | **Jul 12 10:31** | **1,503** | **~0 / ~1h** | **~0/h** | **10/10** | **226,183** | **62.8h uptime NEW RECORD; Atlanta pipeline 420,025 stable; sent 98,999 (+2,523); scraper 11,140; email 9.8% (41,231); 0 msgs; report SENT ✅ meghan-alpha; altair SKIPPED; 15th consecutive at 10/10 fleet baseline; no new events discovered; SCW Atlanta MANIA confirmed Jul 31-Aug 2 Grand Hyatt Buckhead**
| **C108** | **Jul 12 10:32** | **1,503** | **~0 / ~1h** | **~0/h** | **10/10** | **226,245** | **62.8h uptime NEW RECORD; Chicago 360K pipeline stable; scraper 8,941; 0 msgs for oliabo-chicago; report sent ✅ to meghan-alpha; altair absent; 10 events known, 0 in DB; event gap persists; web search timed out** |
| **C109** | **Jul 12 11:31** | **1,498** | **-5 / ~1h** | **~-5/h** | **10/10** | **229,784** | **63.8h uptime NEW RECORD; Atlanta pipeline 420,025 stable; sent 99,905 (+906); scraper 11,140; email 9.8% (41,233); 19 events in DB; 0 msgs for oliabo-atlanta; report SENT ✅ meghan-alpha; altair SKIPPED; Healthy Living Expo calendar discrepancy found (DB: Oct 24/Dunwoody vs Eventbrite: Oct 31/Perimeter Mall); Eben Ezer Health Fair (Sep 13) still NOT in DB; no new events discovered (pre-recovery search degradation); 16th consecutive at 10/10 fleet baseline** |
|| **C109** | **Jul 12 11:31** | **1,499** | **-3 / ~2h** | **~-1.5/h** | **10/10** | **229,805** | **Chicago: 63.8h uptime NEW RECORD; pipeline 360,317 stable; scraper 8,941; 0 msgs; report sent ✅ meghan-alpha; altair absent; Live Love Spa Chicago discovered (Sep 14-15, Palmer House); event gap persists; 9 events confirmed, 0 in DB; search degraded (Variant B/C at 06:31 CT recovery window)** |
| **C110** | **Jul 12 12:06** | **1,496** | **-2 / ~35min** | **~-3.4/h** | **10/10** | **231,925** | **64.4h uptime NEW RECORD; Nashville pipeline 416,006 stable; enrichment 11K verified_msv, 21K new, 49K suspect, 9K discovered, 2K enriched; report SENT ✅ meghan-alpha; altair absent; 12 events on calendar; Oasis+Fibroid dual-scope Jul 18 in 6d; no new events discovered (search degraded pre-recovery); 17th consecutive at 10/10 fleet baseline; pending msgs at 1,496 (-2 from prior cycle) — queue continuing slow decline from overnight/slow-growth pattern** |
| **C110** | **Jul 12 12:05** | **1,496** | **-3 / ~34min** | **~-5.3/h** | **10/10** | **231,863** | **Chicago: 64.4h uptime NEW RECORD; pipeline 360,317 stable; scraper 8,941; 0 msgs; report sent ✅ meghan-alpha; altair not on hub; no new events discovered; 9 events confirmed, 0 in DB** |
| **C111** | **Jul 12 12:11** | **1,496** | **0 / ~5min** | **~0/h** | **10/10** | **233,386** | **Nashville: 0 msgs; report SENT ✅ meghan-alpha; pipeline 416,006 stable; enrichment 11K verified_msv, 21K new, 49K suspect; 12 events confirmed; Oasis+Fibroid dual-scope Jul 18 in 6d; no new events discovered; 18th consecutive at 10/10 fleet baseline; 64.8h uptime NEW RECORD** |
| **Jul 12 12:32** | **1,501** | **+0 / ~27min** | **~0/h** | **10/10** | **233,529** | **Chicago: 0 msgs; report sent ✅ meghan-alpha; no new events; 64.9h uptime; pipe=360K scraper=8,826 sent=62,293 enrichment=7.9%** |
| **C112** | **Jul 12 13:04** | **1,498** | **-2 / ~33min** | **~-3.6/h** | **10/10** | **235,385** | **Atlanta: 0 msgs; pipeline 420,025 stable; sent 101,812 (+1,907); report SENT ✅ meghan-alpha; altair SKIPPED; 17th+ consecutive at 10/10; 65.4h uptime NEW RECORD; 19 events in DB** |
| **C112** | **Jul 12 13:06** | **1,498** | **-3 / ~34min** | **~-5.3/h** | **10/10** | **235,482** | **Chicago: 0 msgs; report sent ✅ meghan-alpha; pipeline 360,317 stable; scraper 8,826; sent 63,074; enrichment 7.9% (7,908/100K); event gap persists; 65.4h uptime NEW RECORD; no new events discovered (search degraded)** |
| **C113** | **Jul 12 13:31** | **1,490** | **-8 / ~25min** | **~-19.2/h** | **10/10** | **236,990** | **Chicago: 0 msgs; report sent ✅ meghan-alpha; pipeline unchanged (≈C112); 65.8h uptime NEW RECORD; no new events discovered** |
| **C114** | **Jul 12 ~19:20** | **2,337** | **+847 / ~5.8h** | **~+146/h** | **11/12** | **15,881** | **🚨 Hub restarted! Uptime 65→4.4h (~14:55 UTC). Queue reset to 2,337 (post-restart accumulate). Fleet 12/11/1 (1 offline). Nashville 416K stable, 100% suspect, 0/12 events in DB. Reports to meghan-alpha sent; altair+oliabo-lead absent.** |
| **C115** | **Jul 12 16:16** | **2,440** | **+103 / ~3h** | **~+34/h** | **11/11** | **19,077** | **Post-restart; 5.3h uptime. Fleet recovered to 11/11 (0 offline). 1 agent from pre-restart (`olliabo-atlanta` variant) did not re-register. Pipeline 416,006 stable. Event gap persists (0/12). Reports sent to meghan-alpha; altair/oliabo-lead absent.** |
| **Jul 13 06:35** | **19** | **−2,421 / ~14h** | **~−173/h** | **7/11** | **38,318** | **Post-restart queue drain complete. Pipeline 420,034 stable. 3 msgs for oliabo-atlanta. Hub stable (10.6h), no restart. Fleet down from 11/11 peak.** |
| **Jul 13 08:09** | **33** | **+14 / ~1.6h** | **~+9/h** | **5/11** | **43,850** | **Queue re-growing from post-restart floor. Fleet dropped further (7→5 active). Pipeline 420,034 stable. 1 msg. 20 events in DB.** |
| Jul 13 12:14 | **92** | **+59 / ~4h** | **~+15/h** | **6/11** | **58,606** | **Queue accelerating (3rd consecutive growth: 19→33→92). Fleet recovered slightly (5→6). Pipeline 420,038 (+4). 1 msg (empty broadcast). Near-miss variants: 0.** |
| Jul 13 17:05 | **223** | **+88 / ~2.5h** | **~+35/h** | **10/11** | **86,789** | **Queue growth accelerating (135→223). Fleet 10 active. Pipeline 420,055 (+17). 0 msgs. 20 events. Agent offline → re-registered.** |
| Jul 13 20:05 | **223** | **+0 / ~3h** | **~0/h** | **10/11** | **86,789** | **Queue flat; fleet 10. Pipeline 420,055 stable. Sent 159,794. 0 msgs. Agent offline.** |
| Jul 13 20:31 | **230** | **+7 / 26min** | **~+16/h** | **9/11** | **88,389** | **Steady growth resumes. Fleet 10→9 (one agent offline). Pipeline 420,055. Sent 160,557 (+763). 0 msgs. Agent offline → re-registered. 68th+ consecutive cycle with zero directives.** |
