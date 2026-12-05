---
name: hardware-liquidation-monitoring
description: Monitor AI-hardware liquidation signals to time cheap buys.
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [liquidation, hardware, ai-bubble, dealsdesk, monitoring, altcloud, early-warning]
    related_skills: [dealsdesk-ecosystem, dealsdesk-pipeline-monitoring, database-permission-handling]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hardware Liquidation Monitoring

Detect the moment the AI-infrastructure bubble bursts and enterprise hardware
(GPUs, servers, HBM) floods the market at distressed prices. This is the
early-warning layer UPSTREAM of DealsDesk deal-hunting: it tells you WHEN to
ramp eBay/B2B-liquidation monitoring, not what specific deal to buy.

## Trigger
- "liquidation wave" / "alt-cloud distress" / "AI bubble burst hardware"
- "tier-2 cloud bankruptcy" / "neocloud" / "GPU debt wall" / "circular financing"
- "tune the Deal Desk to watch for market shifts"
- "when do we buy cheap enterprise hardware"

## The 8-Signal Framework (Brian + Gemini Pro, 2026-09-14)

The leading edge of a hardware liquidation wave is the tier-2 cloud providers
("alt-clouds"/"neoclouds") who over-leveraged to buy GPUs and can no longer
service the debt. When they can't service debt, hardware liquidation is the
fastest way to generate cash. Eight signal categories, ordered by severity base:

1. **tier2_cloud_bankruptcy** (90) — alt-cloud bankruptcy/insolvency/liquidation. THE late trigger (stage 6).
2. **depreciation_trap** (85) — GPU collateral value collapse / margin calls (used-H100 price drop → bank margin call).
3. **debt_servicing_wall** (80) — debt restructuring, missed interest, credit downgrades, CDS stress.
4. **insider_selling_talent_flight** (70) — coordinated insider selling + engineers leaving (know real utilization; stage 2, EARLY).
5. **panic_pricing_pivot** (65) — GPU-rental-rate slashes = distressed cash grab (stage 1, LEADING).
6. **duplicative_capacity_glut** (60) — providers built identical infra; consolidation/failure → excess capacity.
7. **power_grid_ceiling** (55) — PJM-style grid reserve failures → stranded assets.
8. **component_inventory_pileup** (55) — HBM/transformer/packaging order cancellations = halted deployments.

## Liquidation Sequence + Timing (Gemini forensic, 2026-09-14)

Six gated stages; LAG from first signal to hardware hitting eBay/liquidators = 6-9
MONTHS (2-3 quarters; Ch11 freezes assets):

1. GPU rental price cuts (leading) → 2. insider selling → 3. credit downgrade/CDS
widening → 4. missed interest/technical default → 5. failed refinancing ("liquidity
wall") → 6. fire-sale disposal.

Bankruptcy is the LATE trigger; price cuts + insider selling are the EARLIEST signals
(stages 1-2). For early warning, weight insider selling + rental-price cuts.

## Neocloud Watchlist (`NEOCLOUD_PRIORITY`, +5 score boost)

Big-3 (most over-leveraged): CoreWeave (CRWV, $12.9B debt, 5.53 debt-to-equity),
Nebius (NBIS, Nvidia-backed), Lambda (private, $1B senior secured facility).
Tier-3 (early casualties — flood secondary FIRST): Voltage Park, Together AI,
RunPod, Crusoe Energy, GMI Cloud.

## The Depreciation Trap

Neoclouds used GPU-backed debt with 5-6yr depreciation models; real H100 obsolescence
is 2-3yr (H100→B200→Rubin). Used H100 = $15-28k (60-70% of new); burst residual 15-25%
of MSRP. Collateral shortfall gap ~46% → bank margin call → bankruptcy + fire sale.

## The Radar Module

Live implementation: `/home/dealsdesk/scripts/liquidation_radar.py`
writes to `dealsdesk.liquidation_signals` (ecosystem_central).

```bash
python3 liquidation_radar.py --dry-run        # scan + print, no DB write
python3 liquidation_radar.py                  # scan + persist new signals
python3 liquidation_radar.py --alert          # push NEW critical/high to public.successbrian_outbox
python3 liquidation_radar.py --limit 25       # hits per query (default 15)
```

Architecture: 27 HN Algolia queries → title substring-match against a
keyword→signal_type map → score (severity_base + recency bonus) → dedup on URL
→ idempotent insert (only NEW URLs alert). Cron: every 6h
(`30 */6 * * *` as `successbrian`, see `/etc/cron.d/sbos-script-runners`).

The detailed keyword→type map, query list, and table DDL live in
`references/liquidation-radar-detail.md`.

## Data Source (free, no key)

**HN Algolia API is the reliable free primary source** for this class of
monitoring: `https://hn.algolia.com/api/v1/search?query=<q>&tags=story&hitsPerPage=N`.
It is not rate-limited in practice (a 0.2s politeness sleep is plenty) and returns
structured JSON with title/url/created_at/objectID. It already surfaces the key
stories ("CoreWeave, the AI industry's ticking time bomb", "Nvidia's turn in the
CDS funhouse", "Oracle downgraded to BBB-").

When a broader web search is needed, the working SearXNG endpoint for agents is
`http://100.118.196.66:8888/search?q=<q>&format=json`.

**SEC EDGAR (free, machine-readable) — second source, now BUILT.** For public
neoclouds (CRWV, NBIS) the radar also pulls Form 4 (insider selling) + Form 8-K
(material events, incl. Item 2.04 "triggering events"). HN Algolia misses
FT/Bloomberg/credit-market news; SEC EDGAR fills the insider-selling + material-event
gap (first run added 110 signals). See `references/sec-edgar-free-api.md` for endpoint
details + CIKs.

## DB Access (pitfalls — see database-permission-handling too)

- `dealsdesk` schema is **owned by `postgres`**; the `successbrian` role has DML
  (INSERT/SELECT/UPDATE) but **not CREATE**. Add tables via `sudo -u postgres psql
  -d ecosystem_central`, then GRANT SELECT/INSERT/UPDATE (+ USAGE on the bigserial
  seq) to `successbrian`, `dealsdesk`, `altair`.
- The radar connects via unix-socket peer auth as `successbrian`. Cron must
  therefore run **as `successbrian`**, not root (root → "Peer authentication
  failed"). Log to `/home/dealsdesk/logs/` (successbrian-writable), not
  `/var/log/sbos/` (root-only). Root cron scripts instead shell out with
  `sudo -u postgres psql`.

## Pitfalls

- **Entity-only false positives**: a tier-2 cloud name appearing with NO distress
  keyword ("Nebius post-mortem", "Backblaze agreement with CoreWeave") is general
  news, not a signal. The classifier must DROP entity-only matches; only classify
  when a distress keyword is present (entity + bankruptcy keyword → tier2_cloud_bankruptcy).
- **Idempotent alerting**: alert only on genuinely NEW URLs. `ON CONFLICT DO UPDATE`
  without tracking new-vs-existing will re-push the same critical signals every
  run and spam Brian. Track existing URLs first; alert only new critical/high.
- **No DDL in the module**: the radar reads/writes only — the table is DBA-managed.
  A `--init`/`CREATE TABLE IF NOT EXISTS` path inside the module hard-fails under
  the cron user and misleads. Do not re-add it.
- **severity bands**: critical ≥80, high ≥65, medium ≥50, low <50.
- **Recency window**: only flag hits from the last ~180 days; HN Algolia returns
  years-old stories otherwise.

## Phase 2 Roadmap (not yet built)

- n8n workflow on Node Zero: `tier2_cloud_bankruptcy` (or critical `debt_servicing_wall`)
  fires → ramp eBay/B2B liquidator scrapers. This is the complex-conditional
  orchestration, so it belongs in n8n, not a simple cron.
- Additional sources: RSS (DataCenterDynamics / The Register / CRN), PJM grid-reserve
  data, CoreWeave/Lambda GPU-rental pricing pages. (SEC EDGAR insider-selling feed is
  DONE — see Data Source above.)
- Enable `--alert` once Brian approves Telegram push. Note: the SEC stream is granular
  (each Form 4 = one transaction; CoreWeave had 439). Aggregate/threshold before
  enabling --alert, or it spams Telegram.

## References
- `references/liquidation-radar-detail.md` — keyword→signal map, full query list,
  table DDL + grants, and first-scan findings (2026-09-14).
- `references/sec-edgar-free-api.md` — SEC EDGAR endpoints, CIKs, Form 4/8-K gotchas.
