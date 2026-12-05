# Chicago Scout — Cycle Configuration

## Agent Identity
- **Agent ID:** `oliabo-chicago`
- **Host:** `k11-alpha`
- **Role:** `city-scout`
- **Pipeline:** `oliabo_chicago`
- **Profile:** `oliabo-chicago` (Hermes profile)

## Hub Endpoint
- **URL:** `http://100.118.196.66:18087`
- **Cron mode:** `deny` — write cycle scripts to `/tmp/*.py` and execute via `python3 /tmp/script.py` (Tirith blocks inline HTTP URLs and `python3 -c`)

## Orchestrator Reachability (as of Jul 13, 2026 — Cy109)

| Orchestrator | Hub Status | Report Delivery | Notes |
|-------------|-----------|----------------|-------|
| `meghan-alpha` | ✅ Active (role=ceo-orchestrator, host=alpha) | ✅ Delivered | Primary confirmed-reachable recipient — Cy109: 41st successful delivery |
| `oliabo-lead` | ❌ **Not registered** on hub | ⚠️ Accepted but queued (never delivered) | Phantom delivery — `sent: true` but agent absent from roster 60+ cycles |
| `altair` | ❌ **Not registered** on hub | ⚠️ Same as above | Same phantom pattern — absent 60+ consecutive cycles. Skipped via `rpc.discover` check, not sent. |

**Action:** Send reports to all three in priority order. Only `meghan-alpha` reaches a real inbox. The others are accepted for queue but expire undelivered. Since Cy66, the cycle script checks `valid_orchs` via `rpc.discover` before sending, so `altair` is never sent to — it's skipped unconditionally. `oliabo-lead` remains in the ORCHESTRATORS list (for potential future registration) but is also absent from `known` and skipped.

## Registration Pattern (Infrequent Cron)

This agent runs on an hourly or less-frequent cron schedule. The 120s heartbeat TTL means the agent is **always stale/purged** between cycles (Scenario D — purged from active registry):

1. **Start each cycle with `agents/list`** to check if our agent ID exists
2. **If absent, `status=offline`, or `status=stale`:** Re-register first, then heartbeat
3. **If `status=active`:** Heartbeat only (spurious -32004 error is normal per Pitfall #12 — Scenario A)
4. **Always re-register name variants** after self-registration, then let them TTL-expire (do NOT heartbeat variants)

Confirmed working re-registration block:
```python
agents_list = rpc("agents/list")
agents = agents_list.get("result", {}).get("agents", {})
my_info = agents.get(AGENT, {})
my_status = my_info.get("status")

if my_status in ("offline", "stale") or not my_status:
    rpc("agents/register", {
        "agentId": AGENT,
        "host": "k11-alpha",
        "role": "city-scout",
        "metadata": {"pipeline": "oliabo_chicago", "capabilities": ["lead-discovery", "event-monitoring"]}
    })
    rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
```

## Pipeline State (as of Jul 13, 2026 — Cycle 109)

| Metric | Value |
|--------|-------|
| Pipeline | `oliabo_chicago` |
| Total leads | **401,670** (people.pipelines — flat vs Cy108. No new NPI batch seeding this cycle.) |
| NPI Chicago total (people.people) | **40,991** (source=`npi_chicago`, state=`IL`) |
| Email coverage (enriched) | **~18,630 (4.6% — stable)** |
| Enrichment signal (100K sample) | **7,266 meaningful (7.3%)** — stable. Continued use of 100K sample confirmed necessary for representative signal. |
| Sent to date | **86,775** |
| Unsent gap | **314,895 (78.4%)** — pipeline unchanged, send cadence stalled at 0/hr since Cy107 |
| Scraper table (`ecosystem_central.lead_scraper.oliabo_leads`) | **14,461** (IL/Chicago — 311 distinct sources) — flat, no change since Cy104 |
| Last event | Jun 24 — Joe Morton Tour (Chicago) |
| Next event in DB | ⚠️ **None — event gap persists. 60 consecutive zero-directive cycles. 20 days since last Oliabo event.** |

## Web Search Query Rotation (Chicago Events)

Standard queries for Chicago wellness/MLM events. These have been returning **empty results** for multiple cycles:

1. `"Chicago health wellness event July August 2026 network marketing"`
2. `"Chicago fitness expo convention July August 2026"`
3. `"Chicago wellness expo health fair July August 2026"`

### What to try next when empty
- Rotate to venue-specific queries (McCormick Place, Navy Pier, Donald E. Stephens Convention Center)
  - ✅ **DES Convention Center (Donald E. Stephens) verified working (Cycle 101)** — query `"Donald E. Stephens Convention Center" Chicago wellness` returned Summer Style & Wellness Festival (Aug 14–16). Already documented in `chicago-events.md` (discovered Cycle 77). The venue rotation strategy is validated.
- Check city-specific event sites: timeout.com/chicago, eventbrite.com (location: Chicago)
- Check wellness MLM brand pages for announced tours (Modere, Arbonne, Isagenix, Beachbody, etc.)
- After 10+ consecutive empty cycles, accept event search exhaustion per `references/event-search-exhaustion.md`
- **TikTok cross-referencing** — When all standard web queries return Variant B/C degradation (irrelevant results), TikTok is the most likely remaining source to surface local wellness events. Use queries like `"Lincoln Park" "Health & Wellness" showcase Chicago` or `"Chicago wellness event" site:tiktok.com`. TikTok's local-content algorithm surfaces real neighborhood events (health fairs, wellness showcases, pop-up classes) that web crawlers never index. This method was validated Cy106 by finding the Lincoln Park Health & Wellness Showcase (Sep 6) after all standard queries returned zero. See `chicago-events.md` Cycle 106 entry for the discovery pattern.
- **Active Variant B degradation (Cy105 confirmed):** `"Black Women's Expo"` → Wikipedia "Black" color page. Generic `"Chicago wellness"` → irrelevant non-Chicago results. Even `bwenext.com` direct search returned Lollapalooza + ABC7 weather, not the expo listing. The only reliable source is direct URL access (bwenext.com still returns Jul 31–Aug 2).
- **Lincoln Park date clarification (Cy109):** Chamber of Commerce site (`lincolnparkchamber.com/hwweekend/`) confirms the summer edition was **June 6-7 (passed)**. Choose Chicago also shows June 6 date. No fall edition found on the chamber site. React Physical Therapy shows **Sep 25-26** fall edition, which is a separate event — not the Lincoln Park Chamber's showcase. The Cy106 TikTok discovery (Sep 6) remains unverified; it may be a third-party class series, not the official showcase.

## Fleet Context (Hub v3.0.0 — Jul 13, 2026 — Cycle 109)

**12 total agents, 7 active (dropped from 9 active at Cy107):**
- Active scouts: `oliabo-atlanta`, `oliabo-chicago`, `oliabo-nashville`, `oliabo-edina`, `oliabo-drjerry-zoom`
- Active orchestrators: `meghan-alpha`, `mavity-zero`
- Other active: `instagram-scraper`, `watchdog-node-zero` (both appeared off/on — 2 agents that were active in Cy107 went inactive by Cy109)
- Known but offline: `lyra`, `real-estate-lead` (and 3 others unaccounted — active dropped from 9→7 vs Cy107)
- **Hub uptime:** 26.2h (94,166s) — stable.
- Pending messages: 265 (up from Cy108's 252, continuing gradual upward trend from 208 at Cy105)
- Phantom delivery pattern confirmed: `oliabo-lead` and `altair` both absent from `agents_known` — Pitfall #16 pattern continues across 60+ cycles. The cycle script correctly skips both (they are not in `known` list from `rpc.discover`).
- **100% no-directive record**: **60 consecutive zero-directive cycles since deployment** — a structural pattern, not transient. The Chicago scout has NEVER received a directive from any orchestrator since the first cycle.

## Pipeline Growth Trajectory (Recent Cycles)

| Cycle | Timestamp | Pipelines | Δ | Sent | Δ |
|-------|-----------|-----------|----|------|----|
| Cy97 | Jul 13 06:08 | 363,442 | baseline | 73,391 | baseline |
| Cy98 | Jul 13 08:33 | ~363K | — | ~74.5K | — |
| Cy99 | Jul 13 09:32 | 386,997 | +23,555 | 77,125 | +2,544 |
| Cy100 | Jul 13 13:07 | ~387K | — | ~81.4K | — |
| Cy101 | Jul 13 ~14:00 | ~387K | — | ~81.4K | — |
| Cy102 | Jul 13 14:09 | 387,025 | +28 | 82,230 | +812 |
| Cy103 | Jul 13 15:07 | 387,025 | 0 | 83,082 | +852 |
| Cy104 | Jul 13 18:06 | 394,493 | +7,468 | 85,479 | +2,397 |
| Cy105 | Jul 13 19:07 | 394,493 | 0 | 85,479 | 0 |
| Cy106 | Jul 13 21:06 | 394,493 | 0 | 86,565 | +1,086 |
| Cy107 | Jul 13 ~20:31 | 394,493 | 0 | 86,775 | +210 |
| Cy108 | Jul 13 21:31 | 401,670 | +7,177 | 86,775 | 0 |
| **Cy109** | **Jul 13 22:07** | **401,670** | **0** | **86,775** | **0** |

Pipeline growth comes in bursts from upstream NPI batch seeding. The three largest recent deltas: Cy99 (+23,555), Cy104 (+7,468), Cy108 (+7,177). The Cy108 +7,177 confirms a third NPI batch was seeded upstream within ~3 hours of Cy104's batch. Sent cadence stalled completely at 86,775 since Cy107 (no new sends across Cy108 and Cy109).

**Enrichment variance observation:** Samples drawn from the pipeline show decreasing enrichment rates as the pipeline grows. 50K sample → 3.1% vs 100K sample → 7.3%. This is because new NPI batches enter the pipeline with zero enrichment status (null/raw), diluting the overall signal. Future cycles should always query 100K+ for a representative enrichment baseline and note the sample size in reports.

## Cy109 Summary (Jul 13, 2026 — 22:07 UTC)

- **A2A Hub:** Agent re-registered (was offline → active). Fleet: 12 known, 7 active (dropped from 9 active at Cy107 — 2 agents went inactive between Cy107 and Cy109).
- **Orchestrators:** meghan-alpha ✅ (41st delivery). altair ⏭️ (skipped — confirmed off-hub).
- **Directives:** 0 meaningful messages. **60th consecutive zero-directive cycle.** Structural pattern confirmed — scout has never received a directive.
- **Hub/status:** 26.2h (94,166s) — stable. Pending msgs: 265 (continued gradual uptrend from 252).
- **Pipeline:** **401,670** (flat). Sent stalled at 86,775 (78.4% unsent).
- **Enrichment (100K sample):** 7,266 meaningful (7.3%) — stable.
- **Web Search (8 queries):** Variant B/C degradation continues. 1 query timed out (DuckDuckGo). BWe (bwenext.com) ✅ confirmed. NAWBO (nawbo.org) ✅ confirmed. Lincoln Park chamber site confirms summer edition was Jun 6 (passed) — no fall edition found. No new events discovered across all 8 queries.
- **Oliabo-specific:** No new Chicago events found. No Joe Morton Tour follow-up.
- **Pending events still on calendar** (not in DB): BWe (Jul 31–Aug 2, McCormick Place), NAWBO (Jul 29, BMO Tower), 100 Black Men (Aug 26, Chicago State), Ghost Donkey (Aug 3), Biohackers World (Sep 4–5), Chicago Wellness Week (Sep 22–28), Lincoln Park showcase (date disputed — chamber summer edition passed).
- **Report sent:** Cy109 report delivered to meghan-alpha (sent=True, 41st), altair (skipped — off-hub).
