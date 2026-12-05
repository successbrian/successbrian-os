# Liquidation Radar — Build Log & Domain Context (Sep 2026)

## Why it exists
Brian asked to research "the potential of an AI bubble burst," then fed two Gemini Pro
briefs that sharpened the thesis into an actionable watch-list. The radar operationalizes
that watch-list so the Deal Desk reacts to the leading indicator (neocloud distress)
before enterprise hardware floods the secondary market.

## The 20 seed signals captured on first scan (Sep 14 2026)
Grouped by signal_type/severity:

- **tier2_cloud_bankruptcy (critical):** "AI automation startup Relay.app shuts down";
  "Moniker.com shuts down startup without warning".
- **debt_servicing_wall (critical):** "CoreWeave bows to investor pushback on debt linked
  to Anthropic contracts" (FT); "Now it's Nvidia's turn in the CDs funhouse"; "S&P lowers
  Oracle to BBB-/junk-adjacent"; "Big Tech piles on $350B debt to fuel AI data center
  race" (LAT); "Mistral secures $830M debt financing"; "Nvidia, CoreWeave, Nebius: Inside
  the Circular Financing of the GPU Boom".
- **insider_selling_talent_flight (high):** "AI Boom Spurs Insider Selling by Nvidia,
  CoreWeave Billionaires" (Bloomberg).
- **duplicative_capacity_glut (medium):** "Half of planned US data center builds delayed
  or canceled"; "Data center approvals in Texas halted until audits completed".
- **power_grid_ceiling (medium):** "Texas blocks data centers from connecting to grid";
  "The UK Power Grid Has a Phantom Data Center Problem"; "Denmark data center reckoning".
- **component_inventory_pileup (medium):** "SK Hynix HBM4E production in Indiana 2029,
  memory shortage to 2030".

## Gemini neocloud framework (relayed by Brian)
Three most over-leveraged neoclouds (2026 data):
- CoreWeave (CRWV) — $21-27B debt, ~11% avg rate, $1.1B+ debt service in 2025.
- Nebius Group (NBIS) — Nvidia-backed, billions in convertible debt/prepayments, scaling
  power footprint toward 1GW.
- Lambda (private) — $1B senior secured credit facility for GPU purchases; IPO late 2026.

Two failure mechanisms:
1. **Depreciation trap** — GPU-backed debt assumes 5-6yr economic life; real obsolescence
   2-3yr (Hopper H100 -> Blackwell B200 -> Rubin). Used-H100 price collapse = collateral
   evaporates = bank margin calls while billions still owed.
2. **Capex shell game** — customer concentration: Microsoft ~67% of CoreWeave 2025 revenue.
   Hyperscalers rent capacity as OpEx (off-balance-sheet) and can let contracts expire,
   surviving while neoclouds hold idle farms + unpayable debt.

## Source-gap probe (HN Algolia, Sep 14 2026)
- "GPU depreciation" -> 9 hits, but the good ones ("GPU depreciation could be the next big
  crisis for hyperscalers", Nov 2025) are outside the 180-day recency window.
- "GPU collateral" -> strong hits ("GPUs as Collateral — Chip-Based ABS" Sep 2025;
  "Neocloud bubble is a serious danger to the economy" Dec 2025) — also all >180 days old.
- "CoreWeave refinancing" / "Nebius convertible" -> **0 hits** (debt-market stories live on
  FT/Bloomberg, not HN).
- "used H100 price" -> 74 hits, mostly Show HN noise; recent relevant one is "Stoa Markets —
  A Marketplace for GPUs and AI Servers" (Aug 2026, a GPU secondary marketplace emerging).

Conclusion: HN Algolia catches neocloud gossip + tech press well, but debt-market/refinancing
news requires a real news source (RSS: DataCenterDynamics, The Register, CRN) + SEC EDGAR
insider-selling feed. This is the phase-2 priority before enabling `--alert`.

## False-positive fix (precision)
First scan flagged entity-only headlines ("Nebius post-mortem service disruption",
"Backblaze agrees with CoreWeave", "SWE-Rebench by Nebius") as CRITICAL simply because a
neocloud name appeared. Fix: entity-only matches (no distress keyword) are dropped entirely.
This is why the classifier returns `None` when a tier-2 cloud name appears without a
distress keyword.

## Verification
- `python3 liquidation_radar.py --selftest` = 14 checks (classifier precision/accuracy,
  keyword->type map integrity, priority list, scoring bands).
- DB idempotency: dedup on `url`, only NEW critical/high eligible for outbox alert.
