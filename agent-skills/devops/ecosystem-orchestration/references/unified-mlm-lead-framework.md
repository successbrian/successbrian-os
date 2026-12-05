# Unified MLM Lead Framework — Cross-Skin Prospect Routing

**Session:** Aug 17, 2026 — Brian asked "will this system work for all marketing agents that do MLM: Oliabo Lead, Traffic Streemz, Got Backup, Gotta Have Traffic, Systeme.io and others"

**Finding:** Current system is a collection of siloed agents sharing only `people.people` table. The `people.pipelines` table is the only cross-agent structure and it's opaque (just a name string). No semantic routing layer exists.

---

## Current State (Aug 17, 2026)

| Layer | What Exists | Gap |
|-------|-------------|-----|
| **Master People** | `people_unified.people` — 207M rows | ✅ Solid |
| **Pipeline Membership** | `people.pipelines` — 6 pipelines (oliabo_zoom 4.9M, trafficstreemz 4.7M, 4 oliabo geo) | Pipeline name is just a string; no component mapping |
| **Lead Scraping** | `lead_scraper` — 4,911 NPI leads + 45,870 enriched SearXNG leads + 6 niche configs | Per-agent, no cross-skin sharing |
| **Agent Profiles** | oliabo-lead, trafficstreemz, gotbackup, real-estate-lead, onetrade | Each has own SOUL.md, no shared lead protocol |
| **TrafficStreemz Trial** | `ecosystem_central.trafficstreemz` — dedicated table | Isolated; oliabo-lead uses `pipeline.searxng_query_queue` (different schema) |

---

## Missing: Semantic Routing Layer (3 Tables)

```sql
-- 1. Component registry (what each skin sells)
CREATE TABLE mlm_components (
  component_id SERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,           -- 'gotbackup', 'oliabo', 'ght', 'systemeio', 'contactflowcrm', 'le_vel', 'crypto_forex'
  display_name TEXT NOT NULL,
  price_monthly NUMERIC(10,2),
  commission_structure JSONB,
  category TEXT,                        -- 'data_security', 'health', 'traffic', 'email', 'analytics', 'nutrition', 'education'
  skin_id INT REFERENCES mlm_skins(skin_id),
  is_required_for_trial BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Skin registry (TrafficStreemz, CryptoStreemz, AegeanVedaFlow, future skins)
CREATE TABLE mlm_skins (
  skin_id SERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,            -- 'trafficstreemz', 'cryptostreemz', 'aegeanvedaflow'
  display_name TEXT NOT NULL,
  monthly_price NUMERIC(10,2),
  trial_days INT DEFAULT 0,
  required_components INT[],            -- FK to mlm_components.component_id
  description TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Prospect-to-component interest (THE routing layer)
CREATE TABLE prospect_component_interest (
  person_id BIGINT NOT NULL REFERENCES people.people(id),
  component_id INT NOT NULL REFERENCES mlm_components(component_id),
  interest_score NUMERIC(3,2) DEFAULT 0.5,  -- 0.0-1.0 confidence
  source_agent TEXT NOT NULL,         -- which agent detected the signal
  signal_type TEXT,                   -- 'search', 'click', 'purchase', 'webinar', 'form', 'referral'
  metadata JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  PRIMARY KEY (person_id, component_id)
);
CREATE INDEX ON prospect_component_interest (component_id, interest_score DESC);
CREATE INDEX ON prospect_component_interest (person_id);
```

---

## How It Works

**Every agent can:**
1. **Query** `prospect_component_interest` for their component → get scored prospects
2. **Write** interest signals when they find a match (search query hit, email click, webinar attendance, form submit)
3. **Share** prospects without duplicating `people.people` rows
4. **Meghan gets unified view**: "Person X interested in GotBackup (0.8) AND GHT (0.6) AND Oliabo (0.4)"

**Example: TrafficStreemz trial signup**
- Person buys GHT + GotBackup → TrafficStreemz agent writes `prospect_component_interest` for `trafficstreemz_trial` component with score 1.0
- GotBackup agent sees same person has high GHT interest → can cross-sell
- Oliabo Lead sees person in `trafficstreemz` pipeline + high health interest → adds to `oliabo` pipeline

---

## Pipeline Integration (Already Exists)

`people.pipelines` schema (per ecosystem-orchestration skill):
```sql
person_id → people.people(id)
pipeline (text)                    -- 'got_backup', 'le_vel', 'got_traffic', 'systemeio', 'contactflowcrm', 'crypto_forex', 'trafficstreemz_trial', 'trafficstreemz_paid'
status (suspect/prospect/customer/downline/upline/crossline/closed_won/closed_lost/dormant/never_approached)
temperature (cold/warm/hot)
lead_score, distributor_track, ready_close, date_entered/exited
```

**Trigger enforces:** new entries default to `suspect`

**Pipeline cleanup pattern:** DELETE inactive campaigns (releases people back to pool), DELETE closed_lost (no dead-end statuses). Active-only pipeline hygiene.

---

## Agent-to-Component Mapping (Proposed)

| Agent Profile | Owns Component(s) | Reads Component(s) |
|---------------|-------------------|---------------------|
| gotbackup | gotbackup | ght, oliabo, trafficstreemz_trial |
| oliabo-lead | oliabo | gotbackup, ght, trafficstreemz_trial |
| trafficstreemz | trafficstreemz_trial, trafficstreemz_paid, crypto_forex | gotbackup, oliabo, ght, systemeio, contactflowcrm |
| real-estate-lead | (real estate deals) | — |
| onetrade | (trading) | crypto_forex |

---

## Rollout Plan

1. **Create 3 tables** in `ecosystem_central` (or new `mlm_routing` schema)
2. **Seed components** from TrafficStreemz SOUL.md + Oliabo + GotBackup known streams
3. **Seed skins** — TrafficStreemz, CryptoStreemz, AegeanVedaFlow
4. **Add pipeline names** to `people.pipelines` for each component (got_backup, le_vel, got_traffic, systemeio, contactflowcrm, crypto_forex, trafficstreemz_trial, trafficstreemz_paid)
5. **Each agent** adds writes to `prospect_component_interest` in their existing cron/scraping jobs
6. **Meghan dashboard** reads unified view across all components

---

## Related References

- `devops/ecosystem-orchestration/references/sbos-goal-lifecycle.md` — Goal→Project→Task pipeline that would manage this rollout
- `revenue/mlm-skin-system/references/trafficstreemz-final.md` — TrafficStreemz 5-component lineup
- `revenue/mlm-skin-system/references/trafficstreemz-90day-trial-architecture.md` — Trial funnel mechanics
- `revenue/brian-product-architecture/references/trafficstreemz.md` — Two-layer model (skins vs FLOW suite)

---

## Key Insight from Session

> "No — the current system will NOT work for all MLM agents as-is. It's a collection of siloed agents sharing only the `people.people` table. The pipeline table is the only cross-agent structure and it's opaque (just a name string).
> 
> Yes — it CAN work if you add the 3-table layer above. The infrastructure (207M people, A2A hub, cron, AnythingLLM) is solid. The missing piece is the **semantic routing layer** that connects:
> **Skin** → **Required Components** → **Prospect Interest Signals** → **Agent Assignment**"