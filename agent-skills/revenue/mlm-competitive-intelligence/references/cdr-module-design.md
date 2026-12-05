# Contradiction Detection & Resolution (CDR) Module for DKIS — 2026-08-14

## Purpose

Autonomously detect contradictions within our AnythingLLM knowledge base, search the web for resolving evidence, and present findings with **Brian's knowledge as the ultimate authority** — not the web.

## The Problem

Our knowledge base grows from multiple sources:
- Human conversations (Brian's beliefs, decisions, corrections)
- Agent research (web scrapes, API pulls, LLM synthesis)
- Document uploads (PDFs, specs, competitive intel)
- System logs (pricing, commissions, status changes)

**Contradictions are inevitable:**
- "Systeme.io pays 40% recurring" vs "Systeme.io pays 60% lifetime recurring"
- "SAGA has no funnel pages" vs "SAGA has ready-to-share info pages"
- "ContactFlowCRM sends 0 emails" vs "ContactFlowCRM integrates with AWeber for email"
- "Le-Vel is $110/mo" vs "Le-Vel pricing varies by pack"

## CDR Architecture

### Phase 1: Contradiction Detection (Internal)

**Input:** All documents in a workspace (or cross-workspace)

**Detection Methods:**

| Method | Description | Example |
|--------|-------------|---------|
| **Numeric Conflict** | Same entity + same attribute + different values | Systeme.io commission: 40% vs 60% |
| **Boolean Conflict** | Same entity + same boolean attribute + different truth values | "SAGA has funnel pages" = true vs false |
| **Temporal Conflict** | Same fact with different dates/timestamps | "Launched Jan 2026" vs "Launched March 2026" |
| **Source Conflict** | Human statement vs agent research vs document upload | Brian: "CRM sends 0 emails" vs Agent: "CRM integrates with AWeber" |
| **Cross-Workspace Conflict** | Workspace A says X, Workspace B says Y | TrafficStreemz: "Systeme.io = partner" vs ContactFlowCRM: "Systeme.io = competitor" |
| **Semantic Drift** | Same term used with different meanings | "CRM" = ContactFlowCRM vs "CRM" = SAGA's pipeline feature |

**Algorithm:**
```
For each workspace:
  1. Extract all (entity, attribute, value, source, timestamp) tuples
  2. Group by (entity, attribute)
  3. Flag groups where values differ beyond tolerance
  4. Score contradiction severity:
     - Numeric: % difference
     - Boolean: direct opposition
     - Source authority weight: Brian > Human > Document > Agent > Web
  5. Output: Contradiction Report (entity, attribute, values, sources, severity)
```

### Phase 2: Web Evidence Gathering (External)

**For each contradiction found:**

1. **Generate targeted search queries:**
   - `"{entity} {attribute} official"` (e.g., "Systeme.io affiliate commission official")
   - `"{entity} {attribute} 2026"` (current year)
   - `"{entity} {conflicting_value_1} OR {conflicting_value_2}"` (both sides)
   - `"{entity} {attribute} site:{official_domain}"` (authoritative source)

2. **Execute searches** (3-5 per contradiction)

3. **Extract evidence:**
   - Source URL + authority score (official site > docs > blog > forum > social)
   - Direct quote supporting each conflicting value
   - Publication date (recency weight)
   - Author credentials if available

3. **Synthesize web verdict:**
   - Which value does the preponderance of authoritative sources support?
   - Confidence score (0-1)
   - Key evidence URLs

### Phase 3: Brian Authority Override (Human-in-the-Loop)

**CRITICAL RULE:** Web evidence is ADVISORY. Brian's knowledge is AUTHORITATIVE.

**Resolution Protocol:**

```
For each contradiction:
  1. Present to Brian (via daily digest or immediate alert for high-severity):
     
     CONTRADICTION DETECTED: Systeme.io commission rate
     ─────────────────────────────────────────────
     Internal sources:
       • Agent research (2026-08-10): "40% recurring" [source: competitive-intel doc]
       • Brian conversation (2026-08-14): "60% lifetime recurring" [source: conversation]
       • Systeme.io affiliate page (2026-08-14 web): "60% lifetime recurring" [URL]
     
     Web evidence: 60% lifetime recurring (high confidence, official source)
     
     RECOMMENDATION: Update all internal references to 60% lifetime recurring.
     
     ACTION: [Accept web evidence] [Override: Brian knows different] [Defer]
  
  2. Brian responds:
     - "Accept" → System updates knowledge base, marks contradiction resolved
     - "Override: [value]" → System records Brian's value as canonical, flags web as "disputed"
     - "Defer" → Contradiction stays open, re-check in 7 days
  
  3. System learns:
     - If Brian overrides web → increase "Brian authority weight" for this domain
     - If Brian accepts web → increase "web source trust" for that source type
     - Track resolution history for pattern detection
```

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
    conflicting_values JSONB NOT NULL, -- [{"value": "40%", "source": "agent-doc", "timestamp": "..."}, {"value": "60%", "source": "brian-conversation", "timestamp": "..."}]
    severity_score DECIMAL(3,2), -- 0.00-1.00
    detected_at TIMESTAMPTZ DEFAULT NOW(),
    status VARCHAR(20) DEFAULT 'open', -- open, investigating, resolved, deferred, brian-overridden
    resolution_value TEXT, -- the accepted value
    resolution_source VARCHAR(50), -- web, brian, hybrid, deferred
    resolved_at TIMESTAMPTZ,
    resolved_by VARCHAR(50), -- brian, auto, hybrid
    notes TEXT
);

-- Web evidence gathered for contradictions
CREATE TABLE dkis_contradiction_evidence (
    id BIGSERIAL PRIMARY KEY,
    contradiction_id BIGINT REFERENCES dkis_contradictions(id),
    source_url TEXT NOT NULL,
    source_type VARCHAR(50), -- official, documentation, blog, forum, social, news
    authority_score DECIMAL(3,2), -- 0.00-1.00
    supports_value TEXT, -- which conflicting value this supports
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
    source_context TEXT, -- "Brian conversation 2026-08-14", "Brian email 2026-07-20"
    established_at TIMESTAMPTZ DEFAULT NOW(),
    confirmed_by_brian BOOLEAN DEFAULT TRUE,
    overrides_web BOOLEAN DEFAULT FALSE, -- true if Brian explicitly contradicted web
    last_reaffirmed TIMESTAMPTZ,
    notes TEXT
);

-- Source authority weights (learned over time)
CREATE TABLE dkis_source_authority (
    id BIGSERIAL PRIMARY KEY,
    source_type VARCHAR(50), -- brian, official-site, documentation, agent-research, blog, forum, social
    domain_pattern VARCHAR(255), -- e.g., "systeme.io%", "thesaga.app%"
    base_weight DECIMAL(3,2), -- 0.00-1.00
    learned_adjustment DECIMAL(3,2), -- positive or negative based on Brian overrides
    effective_weight DECIMAL(3,2) GENERATED ALWAYS AS (base_weight + learned_adjustment) STORED,
    sample_count INTEGER DEFAULT 0,
    last_updated TIMESTAMPTZ DEFAULT NOW()
);
```

## CDR Query Templates (Per Contradiction)

| # | Template | Purpose |
|---|----------|---------|
| 1 | `"{entity} {attribute} official site"` | Authoritative source |
| 2 | `"{entity} {attribute} 2026"` | Current info |
| 3 | `"{entity} {value_1} OR {value_2}"` | Both sides |
| 4 | `"{entity} {attribute} site:{official_domain}"` | Domain-restricted |
| 5 | `"{entity} {attribute} review comparison"` | Third-party validation |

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

## Alerting: When to Notify Brian Immediately

| Condition | Alert Level |
|-----------|-------------|
| High-severity contradiction (score > 0.8) involving revenue/commission/pricing | **IMMEDIATE** (Telegram + Email) |
| Cross-workspace contradiction affecting strategy | **HIGH** (Daily digest + Telegram) |
| Brian's previous canonical value contradicted by new web evidence | **HIGH** (Daily digest) |
| New contradiction in "Core Entity" (Systeme.io, SAGA, ContactFlowCRM, TrafficStreemz, GHT, Oliabo, Le-Vel, GotBackup) | **HIGH** |
| Low-severity, non-core | **STANDARD** (Daily digest only) |

## Learning Loop: Source Authority Calibration

**Every time Brian overrides web evidence:**
```sql
UPDATE dkis_source_authority 
SET learned_adjustment = learned_adjustment - 0.05,
    sample_count = sample_count + 1,
    last_updated = NOW()
WHERE source_type = 'web' 
  AND (domain_pattern ILIKE '%' || extracted_domain || '%' OR domain_pattern = 'general');
```

**Every time Brian accepts web evidence:**
```sql
UPDATE dkis_source_authority 
SET learned_adjustment = learned_adjustment + 0.02,
    sample_count = sample_count + 1,
    last_updated = NOW()
WHERE source_type = 'web' 
  AND (domain_pattern ILIKE '%' || extracted_domain || '%' OR domain_pattern = 'general');
```

**Brian's direct statements always get base_weight = 1.0** (unchangeable).

## Example: Systeme.io Commission Contradiction (Real Case)

**Detection:**
- Entity: `Systeme.io`
- Attribute: `affiliate_commission_rate`
- Values: `40% recurring` (agent doc, 2026-08-10) vs `60% lifetime recurring` (Brian conversation, 2026-08-14)
- Severity: 0.95 (revenue-critical, direct opposition)

**Web Evidence Gathered:**
1. `systeme.io/affiliate-program` → "60% on every sale... Lifetime recurring" (official, authority 1.0)
2. `blog.affiliate.marketing/systeme.io-review` → "60% lifetime recurring" (blog, authority 0.6)
3. `reddit.com/r/affiliatemarketing/systeme.io` → "60% recurring" (forum, authority 0.3)

**Web Verdict:** 60% lifetime recurring (confidence 0.92)

**Brian Alert:**
> "Systeme.io commission contradiction detected. Internal: 40% vs Brian: 60%. Web confirms 60% lifetime. Accept update?"

**Brian Response:** "Accept. Web is right. Update everything."

**System Action:**
- Update all references to 60% lifetime recurring
- Mark contradiction resolved
- Increase web authority for systeme.io domain
- Log in CDR history

## Risk Mitigations

| Risk | Mitigation |
|------|------------|
| **Web hallucination / outdated info** | Require official domain sources, recency weighting, multiple source confirmation |
| **Brian forgets his own previous decision** | Maintain `dkis_brian_canonical` table, show history in alerts |
| **Contradiction loops** | Track resolution history, auto-defer if same contradiction > 3 times |
| **Over-alerting** | Severity thresholds, batch low-priority into daily digest |
| **False positives (semantic drift)** | NLP similarity check before flagging, require explicit attribute match |

## Implementation Priority

**Phase 1 (Week 1):** Contradiction detection engine (numeric, boolean, temporal)
**Phase 2 (Week 2):** Web evidence gathering + synthesis
**Phase 3 (Week 3):** Brian alerting + canonical knowledge table
**Phase 4 (Week 4):** Source authority learning + cross-workspace detection

---

## Live Test Results (2026-08-14)

### Contradiction 1: SAGA CRM Email Capability — **RESOLVED**
- **Internal belief**: "SAGA doesn't send emails"
- **Web evidence**: SAGA has email marketing at ALL tiers (100/mo Basic, 1,000/mo Plus, Unlimited Pro)
- **Source**: Official pricing page thesaga.app/pricing
- **Impact**: ContactFlowCRM positioning "SAGA has no email" was PARTIALLY FALSE
- **Corrected positioning**: "SAGA has built-in email but with limits (100-1000/mo) and you're locked into THEIR sender. ContactFlowCRM = BYO SendGrid/Mailgun, unlimited, YOUR reputation."

### Contradiction 2: ContactFlowCRM Email Integration — **INTERNAL CANONICAL**
- **Brian's statement**: "ContactFlowCRM sends 0 emails. Integrates with AWeber/GetResponse/Systeme.io via API"
- **Web search**: Failed (ContactFlowCRM is private IP)
- **Resolution**: Brian's word = canonical truth. Recorded in `dkis_brian_canonical`.

### Contradiction 3: Le-Vel Thrive Pricing — **NEEDS BETTER QUERIES**
- **Brian**: "$110/mo for 5 pills in daily pillow pack"
- **Web**: No exact match found; core 3-step system = ~$171-208/mo autoship
- **Status**: Deferred to Brian for exact pack definition.

---

*Module designed: 2026-08-14 | Part of: Daily Knowledge Intelligence System (DKIS) | For: Agent Ecosystem workspace | Tags: contradiction-detection, knowledge-validation, web-evidence, brian-authority, self-correcting-kb, automated-fact-checking*