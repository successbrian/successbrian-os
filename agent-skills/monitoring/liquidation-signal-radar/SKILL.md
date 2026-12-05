---
name: liquidation-signal-radar
description: "Use for the AI hardware liquidation early-warning radar."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
tags: [dealsdesk, liquidation, monitoring, ai-bubble, neocloud, gpu, radar]
related_skills: [dealsdesk-ecosystem, dealsdesk-pipeline-monitoring, intelligence-scouting, revenue-opportunity-scan]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Liquidation Signal Radar

Early-warning monitor that detects the moment tier-2 cloud providers ("neoclouds")
can no longer service their GPU debt and begin liquidating enterprise hardware.
Built for Brian's hardware-flip business: when a signal fires, that's the cue to
ramp eBay + B2B liquidator monitoring for surplus enterprise gear.

## Artifacts
- Module: `/home/dealsdesk/scripts/liquidation_radar.py`
- Table:  `dealsdesk.liquidation_signals` (ecosystem_central)
- Cron:   `30 */6 * * *` in `/etc/cron.d/sbos-script-runners` (runs as `successbrian`)
- Second brain topics: `dealsdesk-liquidation-radar`, `neocloud-depreciation-trap-framework`, `liquidation-radar-source-gap`

## Signal framework (Brian + Gemini Pro, Sep 2026)
8 signal types, ordered by severity_base. Score = base + recency bonus (<=7d +5,
<=30d +3, <=90d +1), capped 100, with a +5 boost when a priority neocloud matches.

| signal_type | base | meaning |
|---|---|---|
| tier2_cloud_bankruptcy | 90 | alt-cloud bankruptcy / insolvency / liquidation (THE TRIGGER) |
| depreciation_trap | 85 | GPU collateral value collapse / margin calls |
| debt_servicing_wall | 80 | refinancing struggle, missed interest, downgrades, CDS stress |
| insider_selling_talent_flight | 70 | insider selling + engineer exodus |
| panic_pricing_pivot | 65 | GPU rental rate slashes / pricing model pivots |
| duplicative_capacity_glut | 60 | DC cancellations / startup consolidation / oversupply |
| power_grid_ceiling | 55 | grid reserve failures / stranded assets |
| component_inventory_pileup | 55 | HBM / transformer / advanced-packaging order cancellations |

Severity bands: >=80 critical, >=65 high, >=50 medium, else low.

## Priority neocloud watchlist
CoreWeave (CRWV; $21-27B debt ~11%, $1.1B+ debt service in 2025), Nebius (NBIS;
Nvidia-backed, convertible debt, scaling to 1GW), Lambda (private; $1B senior
secured facility, IPO late 2026). `NEOCLOUD_PRIORITY` entities get +5 score boost.

Structural vulnerabilities behind the thesis:
- **DEPRECIATION TRAP** — GPU-backed debt assumes 5-6yr GPU economic life, but real
  obsolescence is 2-3yr (H100 -> B200 -> Rubin). Used-H100 price collapse evaporates
  collateral -> margin calls while debt remains.
- **CAPEX SHELL GAME** — customer concentration (Microsoft ~67% of CoreWeave 2025
  revenue). Hyperscalers rent neocloud capacity as OpEx (off-balance-sheet) and can
  walk away at contract expiry, leaving idle farms + unpayable debt.

## Run
```
python3 liquidation_radar.py --selftest   # 14-check classifier/scoring smoke test
python3 liquidation_radar.py --dry-run    # scan + print, no DB write
python3 liquidation_radar.py              # scan + persist (idempotent, dedup on URL)
python3 liquidation_radar.py --alert      # also push NEW critical/high to outbox (Telegram)
python3 liquidation_radar.py --limit N    # hits per query (default 15)
```

## Extend
- New signal: add keyword to `KEYWORD_SIGNAL_MAP` + severity to `SEVERITY_BASE` + a
  query to `QUERIES`.
- New watchlist entity: append to `TIER2_CLOUDS` (and `NEOCLOUD_PRIORITY` if top-tier).
- Classifier is title substring match; entity-only mentions are dropped (precision
  over recall). After edits run `--selftest` then `--dry-run` to eyeball false positives.

## Pitfalls (learned the hard way)
- **DB DDL:** `dealsdesk` schema is OWNED BY postgres; `successbrian` has DML only
  (no CREATE). Create tables/indexes via `sudo -u postgres psql -d ecosystem_central`,
  then `GRANT ... TO successbrian, dealsdesk, altair` INCLUDING `USAGE` on the bigserial
  seq. The module deliberately does no DDL (there is no `--init` flag).
- **Cron peer-auth:** the radar connects via unix socket as `successbrian` (peer auth).
  A `root` cron entry FAILS with "Peer authentication failed". Run cron as `successbrian`
  and log to `/home/dealsdesk/logs/` (successbrian-writable), NOT `/var/log/sbos/`
  (root-only). Existing root scripts shell out via `sudo -u postgres psql`.
- **Idempotency / alert-spam:** only NEW URLs are eligible for alerting; existing URLs
  are UPDATE-only (last_seen + score GREATEST). Without this, `--alert` re-pings the
  same critical signals every run.
- **Source coverage gap:** HN Algolia alone MISSES debt-market news — "CoreWeave
  refinancing"/"Nebius convertible" return 0 HN hits (those are FT/Bloomberg/credit
  stories). The strongest depreciation/collateral stories are a Nov-Dec 2025 wave,
  outside the 180-day recency window. Before enabling `--alert`, add RSS
  (DataCenterDynamics, The Register, CRN) + SEC EDGAR insider-selling feed, or alerts
  stay HN-only blind spots.

## Collector technique
HN Algolia API (`https://hn.algolia.com/api/v1/search?tags=story&query=...`) is a
reliable FREE no-key search source for building scrapers. Multi-word queries are AND'd
(return 0 hits); prefer single strong terms (company names, "bankruptcy") over phrases.
Local SearXNG :8891 has dead engines (bing/qwant unresponsive; only hn_algolia works);
the agent SearXNG at `100.118.196.66:8888` returns real results.

## References
- `references/liquidation-radar-build-sep2026.md` — build log, the 20 seed signals
  found, full Gemini neocloud framework, and the source-gap probe results.
- `references/flip-candidate-integration.md` — wiring spec for radar →
  DealsDesk flip candidate queue (file paths, functions, schema, margin math).

## Downstream Integration: DealsDesk Flip Candidate Queue
The radar's `dealsdesk.liquidation_signals` table is the upstream trigger.
The downstream path wires signals into a scored flip-candidate queue:

1. Signal fires in `liquidation_signals` (severity critical/high)
2. New function `insert_flip_candidate()` in `/home/dealsdesk/dealsdesk_agent.py`
   reads the signal, looks up grade via `grading_engine.find_market_value()`
   (`/home/dealsdesk/grading_engine.py:354`), computes fee-aware margin via
   `scoring_formulas.calc_net_margin()` (`/home/dealsdesk/scripts/scoring_formulas.py:365`),
   and INSERTs into `dealsdesk.flip_candidates`.
3. Flip candidates surfaced via `/api/flip-candidates` endpoint
   (in `/home/dealsdesk/deal_api.py`, not yet implemented).

Schema: `dealsdesk.flip_candidates` — id, source_signal, item, grade,
source_price, sold_price_estimate, fees, shipping, net_margin, confidence,
created_at, status. Index on (status, net_margin DESC, confidence DESC).
Does NOT yet exist — create via `sudo -u postgres psql`, then GRANT DML.
Note: `arbitrage_opportunities` table partially overlaps (has buy_price,
sell_price, fees, shipping_cost, net_margin_pct) but lacks signal provenance.

Margin formula: `net_margin = (estimated_resale * 0.87 - (purchase + shipping + refurb))
/ (purchase + shipping + refurb) * 100`. Threshold: 20% (dealsdesk.yaml:521).
Enterprise cards often fail at small spreads — a Tesla P40 at source $239
vs eBay sold $265 yields net_margin = -9.2% (fails). Consider a 10% secondary
tier for `panic_pricing_pivot` signals or require source 30%+ below eBay sold.

Cron cadence for the flip-candidate pipeline: every 6h (matches radar schedule
`30 */6 * * *`). See integration spec at `/home/successbrian/flip_candidate_integration_spec.txt`.
