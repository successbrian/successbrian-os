# Contradiction Detection & Resolution (CDR) Module — Reference Architecture

**Created:** 2026-08-14  
**Context:** Live-tested during SAGA vs ContactFlowCRM competitive intelligence session

---

## Purpose

Autonomously detect contradictions within AnythingLLM knowledge base, search web for resolving evidence, present findings with **Brian's knowledge as ultimate authority** — not the web.

---

## Phase 1: Contradiction Detection (Internal)

**Input:** All documents in workspace(s)

**Detection Methods:**

| Method | Description | Example |
|--------|-------------|---------|
| **Numeric Conflict** | Same entity + attribute + different values | Systeme.io commission: 40% vs 60% |
| **Boolean Conflict** | Same entity + boolean attribute + different truth values | "SAGA has funnel pages" = true vs false |
| **Temporal Conflict** | Same fact with different dates/timestamps | "Launched Jan 2026" vs "March 2026" |
| **Source Conflict** | Human statement vs agent research vs document | Brian: "CRM sends 0 emails" vs Agent: "CRM integrates with AWeber" |
| **Cross-Workspace Conflict** | Workspace A says X, Workspace B says Y | TrafficStreemz: "Systeme.io = partner" vs ContactFlowCRM: "Systeme.io = competitor" |
| **Semantic Drift** | Same term used with different meanings | "CRM" = ContactFlowCRM vs "CRM" = SAGA's pipeline |

**Algorithm:**
```
For each workspace:
  1. Extract all (entity, attribute, value, source, timestamp) tuples
  2. Group by (entity, attribute)
  3. Flag groups where values differ beyond tolerance
  4. Score severity (numeric % diff, boolean opposition, source authority weight)
  5. Output: Contradiction Report
```

**Source Authority Weights (baseline):**
- Brian direct statement: 1.0 (immutable)
- Official vendor site: 0.9
- Documentation: 0.8
- Agent research: 0.6
- Blog/third-party: 0.4
- Forum/social: 0.2

---

## Phase 2: Web Evidence Gathering (External)

**For each contradiction, generate targeted searches:**

| # | Template | Purpose |
|---|----------|---------|
| 1 | `"{entity} {attribute} official"` | Authoritative source |
| 2 | `"{entity} {attribute} 2026"` | Current info |
| 3 | `"{entity} {value_1} OR {value_2}"` | Both sides |
| 4 | `"{entity} {attribute} site:{official_domain}"` | Domain-restricted |
| 5 | `"{entity} {attribute} review comparison"` | Third-party validation |

**Extract per source:**
- URL + authority score
- Direct quote supporting each value
- Publication date (recency weight)
- Author credentials

**Synthesize:** Which value does preponderance of authoritative sources support? Confidence score (0-1).

---

## Phase 3: Brian Authority Override (Human-in-the-Loop)

**CRITICAL RULE:** Web evidence is ADVISORY. Brian's knowledge is AUTHORITATIVE.

**Resolution Protocol:**
```
For each contradiction:
  1. Present to Brian (immediate alert for high-severity, daily digest for standard):
     
     CONTRADICTION: Systeme.io commission rate
     ─────────────────────────────────────────────
     Internal sources:
       • Agent research (2026-08-10): "40% recurring" [competitive-intel doc]
       • Brian conversation (2026-08-14): "60% lifetime recurring"
       • systeme.io/affiliate-program (2026-08-14 web): "60% lifetime recurring"
     
     Web verdict: 60% lifetime recurring (confidence 0.92, official source)
     
     RECOMMENDATION: Update all internal references to 60% lifetime recurring.
     
     ACTION: [Accept web evidence] [Override: Brian knows different] [Defer]
  
  2. Brian responds:
     - "Accept" → Update KB, mark resolved
     - "Override: [value]" → Record Brian's value as canonical, flag web as disputed
     - "Defer" → Stays open, re-check in 7 days
  
  3. System learns:
     - Brian overrides web → increase "Brian authority weight" for this domain
     - Brian accepts web → increase "web source trust" for that source type
```

---

## Data Models (PostgreSQL)

```sql
-- Contradictions detected
CREATE TABLE dkis_contradictions (
    id BIGSERIAL PRIMARY KEY,
    run_id BIGINT REFERENCES dkis_runs(id),
    workspace_slug VARCHAR(100),
    entity_name VARCHAR(255) NOT NULL,
    attribute_name VARCHAR(100) NOT NULL,
    conflict_type VARCHAR(50), -- numeric, boolean, temporal, semantic, cross-workspace
    conflicting_values JSONB NOT NULL,
    severity_score DECIMAL(3,2),
    detected_at TIMESTAMPTZ DEFAULT NOW(),
    status VARCHAR(20) DEFAULT 'open',
    resolution_value TEXT,
    resolution_source VARCHAR(50), -- web, brian, hybrid, deferred
    resolved_at TIMESTAMPTZ,
    resolved_by VARCHAR(50),
    notes TEXT
);

-- Web evidence gathered
CREATE TABLE dkis_contradiction_evidence (
    id BIGSERIAL PRIMARY KEY,
    contradiction_id BIGINT REFERENCES dkis_contradictions(id),
    source_url TEXT NOT NULL,
    source_type VARCHAR(50), -- official, documentation, blog, forum, social, news
    authority_score DECIMAL(3,2),
    supports_value TEXT,
    direct_quote TEXT,
    publication_date DATE,
    author_credentials TEXT,
    extracted_at TIMESTAMPTZ DEFAULT NOW(),
    extraction_confidence DECIMAL(3,2)
);

-- Brian's canonical knowledge (authority overrides)
CREATE TABLE dkis_brian_canonical (
    id BIGSERIAL PRIMARY KEY,
    workspace_slug VARCHAR(100),
    entity_name VARCHAR(255),
    attribute_name VARCHAR(100),
    canonical_value TEXT NOT NULL,
    source_context TEXT,
    established_at TIMESTAMPTZ DEFAULT NOW(),
    confirmed_by_brian BOOLEAN DEFAULT TRUE,
    overrides_web BOOLEAN DEFAULT FALSE,
    last_reaffirmed TIMESTAMPTZ,
    notes TEXT
);

-- Source authority weights (learned over time)
CREATE TABLE dkis_source_authority (
    id BIGSERIAL PRIMARY KEY,
    source_type VARCHAR(50),
    domain_pattern VARCHAR(255),
    base_weight DECIMAL(3,2),
    learned_adjustment DECIMAL(3,2),
    effective_weight DECIMAL(3,2) GENERATED ALWAYS AS (base_weight + learned_adjustment) STORED,
    sample_count INTEGER DEFAULT 0,
    last_updated TIMESTAMPTZ DEFAULT NOW()
);
```

---

## Integration with DKIS Daily Loop

```
Daily 6 AM:
  1. KNOWLEDGE INVENTORY
  2. CONTRADICTION DETECTION (NEW) → CDR Phase 1
  3. WEB EVIDENCE FOR CONTRADICTIONS (NEW) → CDR Phase 2
  4. GAP ANALYSIS & QUERY GENERATION
  5. WEB INTELLIGENCE GATHERING (regular DKIS)
  6. PROCESSING & ENRICHMENT
  7. KNOWLEDGE BASE UPDATE
  8. HUMAN ALERTING (includes CDR findings)
```

---

## Alerting Thresholds

| Condition | Alert Level |
|-----------|-------------|
| High-severity (>0.8) involving revenue/commission/pricing | IMMEDIATE (Telegram + Email) |
| Cross-workspace contradiction affecting strategy | HIGH (Daily digest + Telegram) |
| Brian's canonical value contradicted by new web evidence | HIGH (Daily digest) |
| New contradiction in "Core Entity" (Systeme.io, SAGA, ContactFlowCRM, TrafficStreemz, GHT, Oliabo, Le-Vel, GotBackup) | HIGH |
| Low-severity, non-core | STANDARD (Daily digest only) |

---

## Learning Loop: Source Authority Calibration

```sql
-- Brian overrides web
UPDATE dkis_source_authority 
SET learned_adjustment = learned_adjustment - 0.05,
    sample_count = sample_count + 1,
    last_updated = NOW()
WHERE source_type = 'web' 
  AND (domain_pattern ILIKE '%' || extracted_domain || '%' OR domain_pattern = 'general');

-- Brian accepts web
UPDATE dkis_source_authority 
SET learned_adjustment = learned_adjustment + 0.02,
    sample_count = sample_count + 1,
    last_updated = NOW()
WHERE source_type = 'web' 
  AND (domain_pattern ILIKE '%' || extracted_domain || '%' OR domain_pattern = 'general');
```

---

## Live Test Results — 2026-08-14

| Contradiction | Internal | Web Verdict | Resolution |
|---------------|----------|-------------|------------|
| SAGA email capability | "No email" (Brian belief) | **Email at ALL tiers**: BASIC 100/mo, PLUS 1K/mo, PRO ∞ | **Accepted web** — Updated competitive positioning |
| ContactFlowCRM email | "0 native, integrates with AWeber/Systeme.io" (Brian) | N/A (private IP) | **Brian canonical** — Recorded in dkis_brian_canonical |
| Le-Vel pricing | "$110/mo 5-pill pack" (Brian) | Core 3-step ~$171-208/mo autoship; DFT DUO $102-112 | **Deferred to Brian** — No exact 5-pill pack found |

---

## Key Principles

1. **Private IP contradictions** → straight to `dkis_brian_canonical` (web cannot resolve)
2. **Public competitor contradictions** → web CAN resolve via official sites
3. **Query engineering is critical** — brand + "pricing" + "pack" + "cost" for MLM companies
4. **Brian's knowledge = ground truth** for our IP. Web = ground truth for public competitors.
5. **Self-correcting KB** — learns which sources to trust per domain over time