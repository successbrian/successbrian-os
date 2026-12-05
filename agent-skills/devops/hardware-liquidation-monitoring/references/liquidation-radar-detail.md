# Liquidation Radar — Detail Reference (2026-09-14)

Implementation detail behind `hardware-liquidation-monitoring`. The canonical
source of truth is `/home/dealsdesk/scripts/liquidation_radar.py`; this file is
the condensed knowledge bank for extending/repairing it.

## Table DDL (run as postgres)

```sql
CREATE TABLE IF NOT EXISTS dealsdesk.liquidation_signals (
    id                bigserial PRIMARY KEY,
    signal_type       text NOT NULL,
    severity          text NOT NULL DEFAULT 'medium',   -- critical/high/medium/low
    source            text NOT NULL DEFAULT 'hn_algolia',
    headline          text NOT NULL,
    url               text NOT NULL UNIQUE,             -- dedup key
    matched_keywords  text[],
    matched_entities  text[],
    score             numeric NOT NULL DEFAULT 0,       -- 0-100
    raw_data          jsonb,
    status            text NOT NULL DEFAULT 'new',      -- new/acked/dismissed/acted
    first_seen        timestamptz NOT NULL DEFAULT now(),
    last_seen         timestamptz NOT NULL DEFAULT now(),
    created_at        timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_liquidation_signals_type_sev      ON dealsdesk.liquidation_signals (signal_type, severity);
CREATE INDEX idx_liquidation_signals_first_seen    ON dealsdesk.liquidation_signals (first_seen DESC);
GRANT SELECT, INSERT, UPDATE ON dealsdesk.liquidation_signals TO successbrian, dealsdesk, altair;
GRANT USAGE, SELECT ON SEQUENCE dealsdesk.liquidation_signals_id_seq TO successbrian, dealsdesk, altair;
```

## Tier-2 cloud entity watch-list

CoreWeave, Lambda Labs/Lambda, Nebius, Crusoe, Together AI/Together, Core
Scientific, IREN, Applied Digital, Northern Data, Vultr, Paperspace, RunPod,
Vast.ai, Fluidstack, TensorWave, Voltage Park, SF Compute, Hyperbolic, Replicate,
Baseten, Modal, Nscale, Prometheus, Foundry, Denvr, Cerebras, Groq, Sambanova,
Tenstorrent.

## Keyword → signal_type map (substring, case-insensitive)

Bankruptcy/trigger: bankrupt, bankruptcy, insolvent, insolvency, liquidation,
liquidate, "winding down", "shuts down", "shut down", "ticking time bomb",
"chapter 11", "fire sale", distressed.

Debt wall: default, "missed interest", "missed payment", downgrade, downgraded,
cds, "credit default swap", "credit rating", creditworthiness, "junk bond",
refinanc, covenant, restructur, debt, writedown, write-down, impairment, bearish,
"bad news".

Panic pricing: "price cut", "slashes prices", "slash prices", "price war",
"price drop", "free compute", undercut.

Insider/talent: "insider selling", "cash out", "cashs out", "sells shares",
"sell shares", "talent flight", "engineers leave".

Capacity glut: oversupply, glut, "excess capacity", surplus, canceled, cancelled,
delayed, halted, suspended, consolidat.

Power grid: "power grid", pjm, "stranded asset", "grid capacity", "power permit",
"reserve margin", grid.

Components: hbm, "high bandwidth memory", "order cancellation", "order canceled",
"memory glut", "memory shortage", "semiconductor glut", "advanced packaging".

## Scoring

- severity_base per type: tier2_cloud_bankruptcy 90, debt_servicing_wall 80,
  insider_selling_talent_flight 70, panic_pricing_pivot 65, duplicative_capacity_glut 60,
  power_grid_ceiling 55, component_inventory_pileup 55.
- recency bonus: ≤7d +5, ≤30d +3, ≤90d +1, else 0 (older than 180d dropped entirely).
- score = min(100, base + bonus). severity: ≥80 critical, ≥65 high, ≥50 medium, else low.

## Classification rules (order matters)

1. If title has no distress keyword AND no entity → drop.
2. If title has entity but NO distress keyword → drop (precision fix; avoids
   "Nebius post-mortem" / "Backblaze agreement with CoreWeave" false positives).
3. If entity + hard-bankruptcy keyword → force tier2_cloud_bankruptcy.
4. Otherwise pick the highest-severity signal_type among matched keywords.

## First-scan findings (20 signals, 2026-09-14)

Critical/high of note:
- "CoreWeave bows to investor pushback on debt linked to Anthropic contracts" (FT) — debt_servicing_wall
- "AI Boom Spurs Insider Selling by Nvidia, CoreWeave Billionaires" (Bloomberg) — insider_selling
- "S&P Global lowered Oracle's creditworthiness from BBB to BBB-" — debt_servicing_wall
- "Now it's Nvidia's turn in the CDS funhouse" — debt_servicing_wall
- "Big Tech piles on $350B in debt to fuel AI data center race" (LA Times) — debt_servicing_wall
- "Half of planned US data center builds delayed or canceled" (Tom's Hardware) — capacity glut
- "AI automation startup Relay.app shuts down" (TechCrunch) — tier2_cloud_bankruptcy
- "Texas blocks data centers from connecting to grid" (Ars Technica) — power grid
- "SK Hynix HBM4E production ... memory shortage to 2030" (Reuters) — components

## Cron

```
# liquidation-radar: AI hardware liquidation early-warning signal scan (every 6h)
30 */6 * * * successbrian /usr/bin/python3 /home/dealsdesk/scripts/liquidation_radar.py >> /home/dealsdesk/logs/liquidation-radar.log 2>&1
```
