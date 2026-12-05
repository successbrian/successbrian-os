---
name: income-stream-taxonomy
description: Manage 3-level revenue taxonomy with rollup views.
category: devops
tags: [postgres, schema-design, revenue-tracking, dashboard, hierarchy, agent-mapping]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Income Stream Taxonomy Management

**When to use:** Any time you need to define, restructure, or query the ecosystem's revenue streams — adding new streams, changing ownership, building dashboard views, or migrating from flat to hierarchical taxonomy.

**Core principle:** Revenue streams are not a flat list. They organize into **Systems** (what you manage), **Stream Groups** (P&L rollups), and **Streams** (transaction-level). Each level has different consumers: CEO (system), VP (group), Operator (stream).

---

## 0. GRAPH NOT TREE — the multi-purpose correction (2026-09-12)

**CRITICAL, learned after months of confusion:** Brian's activities are MULTI-PURPOSE.
A single activity (blogging, video, email, deal sourcing, systeme.io, DealsDesk itself)
can FEED leads AND MONETIZE via affiliate AT THE SAME TIME. The 3-level hierarchy below
(System → Stream Group → Stream) is a **revenue-accounting view**, NOT a workflow model.
Its single-parent FKs AMPUTATE a thing's second purpose the moment a row is written.

The golden questions are NEVER "which bucket does X go in" — they are:
1. **What does this FEED?** (outputs: leads → which streams, intel → which builds)
2. **How does this MONETIZE?** (revenue paths: affiliate, sales, commissions)

A thing can have MULTIPLE answers to each. Blogging feeds leads AND monetizes affiliate.
DealsDesk is an operation (price intel → ecosystem builds) AND has gated revenue
(pallet/deal flipping). Every "which bucket" question RE-CREATES the tree.

Model Brian's work as a GRAPH (nodes + typed edges: `feeds`, `monetizes`,
`runs_through`, `blocked_by`) — see the `brian-workflow-graph-model` skill for the full
method, and its `references/gate-based-priority.md` for the WSJF / Cost-of-Delay
"priority derived from gates" formula (priority is computed from gate state, not hand-set).

Concrete example from this session — the same revenue thing was stored THREE times under
THREE names with no link: Oliabo = `initiatives`(absent) + `money_flow_systems.oliabo_mlm`
+ `sbos_goals`("Oliabo MLM to $5k/mo"). The graph fixes this by storing each thing ONCE
as a node with edges to its roles.

The 3-level money_flow hierarchy below is still valid for **P&L rollup accounting** —
just don't mistake it for a complete model of how Brian's work connects.

## 1. SCHEMA ARCHITECTURE

### Core Tables
```sql
-- Transaction log (append-only, immutable after insert)
money_flow (
  id, transaction_type, category, amount, description,
  build_id, monthly_plan_id, flip_sale_id, date,
  created_at, updated_at,
  owning_agent, pg_database, pg_schema, pg_tables,
  n8n_workflow_ids, anythingllm_workspace_ids, code_repo_paths,
  stream_tier, system, stream_group    -- hierarchy columns
)

-- System registry (11-15 rows)
money_flow_systems (
  system_key PK, name, owner_agent, workspaces TEXT[],
  status (live|building|pre-launch|planned|holding),
  target_monthly_revenue, created_at
)

-- Stream group registry (30-50 rows)
money_flow_stream_groups (
  group_key PK, system_key FK, name, description,
  target_monthly_revenue
)
```

### Hierarchy Rules
| Level | Count | Consumer | Typical Query |
|-------|-------|----------|---------------|
| System | 11-15 | CEO / Meghan | `vw_system_rollup` — target vs actual, % of goal |
| Stream Group | 35-45 | VP / Specialist | `vw_system_performance` — group P&L detail |
| Stream | 80-120 | Operator / Agent | `vw_stream_performance` — transaction drill-down |

---

## 2. STREAM TIER TAXONOMY

| Tier | Meaning | Examples |
|------|---------|----------|
| `primary` | Core business, active revenue | hardware_pallet_sourcing, ai_appliance_hardware_sales, gotbackup_personal_sales |
| `secondary` | Building, smaller revenue | social_youtube_ads, saas_contactflowcrm, re_tax_lien_certificates |
| `support` | Tracking, passive, trading | crypto_spot_long, options_wheel, pf_budget_tracking |
| `pre-revenue` | Incubator, graduates on first $1 | incubator_cryptostreemz, incubator_contactflowcrm |
| `archived` | Dead/merged, keep for history | (migrate from other tiers) |

**Migration rule:** Streams move `pre-revenue` → `secondary` → `primary` on sustained revenue. Move to `archived` when confirmed dead.

---

## 3. CHECK CONSTRAINT MANAGEMENT

The `money_flow_category_check` constraint enforces valid stream keys. **Always update it when adding streams.**

```sql
-- Pattern: Drop → Recreate with full array
ALTER TABLE money_flow DROP CONSTRAINT money_flow_category_check;
ALTER TABLE money_flow ADD CONSTRAINT money_flow_category_check 
  CHECK (category = ANY (ARRAY[...all valid keys...]::text[]));
```

**Pitfall:** Forgetting to include legacy stream keys (e.g., `hardware_sourcing_flipping`, `affiliate_sales`) breaks existing transactions. Always include old keys in the new array.

---

## 4. REFERENCE ROW PATTERN

Every stream gets an `adjustment` row with $0 amount — this is the **stream definition**, not a transaction.

```sql
INSERT INTO money_flow (transaction_type, category, amount, description, 
  owning_agent, pg_database, pg_schema, pg_tables, 
  n8n_workflow_ids, anythingllm_workspace_ids, code_repo_paths, 
  stream_tier, system, stream_group)
VALUES ('adjustment', 'stream_key', 0.00, 'STREAM REF: Human-readable purpose and targets.',
  'owner-agent (role), co-owner (role), altair (infra)',
  'ecosystem_central, successbrian_os', 'public, successbrian_os',
  '{relevant_tables}', '{n8n_workflows}', '{workspaces}', '{repo_paths}',
  'primary|secondary|support|pre-revenue', 'system_key', 'group_key');
```

**Required fields for dashboard wiring:**
- `anythingllm_workspace_ids` — maps to actual AnythingLLM workspace slugs
- `owning_agent` — maps to real Hermes profile names
- `system` + `stream_group` — enables rollup views

---

## 5. ROLLUP VIEWS

### System Rollup (CEO Dashboard)
```sql
CREATE OR REPLACE VIEW vw_system_rollup AS
SELECT mfs.system_key, mfs.name, mfs.status, mfs.owner_agent, mfs.target_monthly_revenue,
  COALESCE(SUM(CASE WHEN mf.transaction_type = 'income' THEN mf.amount END), 0) as revenue,
  COALESCE(SUM(CASE WHEN mf.transaction_type = 'expense' THEN mf.amount END), 0) as expenses,
  COALESCE(SUM(CASE WHEN mf.transaction_type = 'profit' THEN mf.amount END), 0) as profit,
  ROUND(100.0 * revenue / NULLIF(mfs.target_monthly_revenue, 0), 1) as pct_of_target
FROM money_flow_systems mfs
LEFT JOIN money_flow mf ON mf.system = mfs.system_key
GROUP BY mfs.system_key;
```

### Group Performance (VP Dashboard)
```sql
CREATE OR REPLACE VIEW vw_system_performance AS
SELECT mfs.system_key, mfs.name, mfsg.group_key, mfsg.name,
  mfsg.target_monthly_revenue,
  SUM(CASE WHEN mf.transaction_type = 'income' THEN mf.amount END) as revenue,
  SUM(CASE WHEN mf.transaction_type = 'expense' THEN mf.amount END) as expenses,
  SUM(CASE WHEN mf.transaction_type = 'profit' THEN mf.amount END) as profit
FROM money_flow_systems mfs
JOIN money_flow_stream_groups mfsg ON mfsg.system_key = mfs.system_key
LEFT JOIN money_flow mf ON mf.system = mfs.system_key AND mf.stream_group = mfsg.group_key
GROUP BY mfs.system_key, mfsg.group_key;
```

---

## 6. AGENT OWNERSHIP MAPPING

Each System has a **single primary owner agent** (real Hermes profile). Co-owners listed in `owning_agent` on streams.

| System | Owner Agent | Profile Must Exist |
|--------|-------------|-------------------|
| hardware_ecosystem | dealsdesk | ✅ |
| ai_appliance_stack | dealsdesk, brian, content-specialist | ✅ |
| gotbackup_mlm | gotbackup | ✅ |
| oliabo_mlm | oliabo-lead | ✅ |
| cryptostreemz_platform | cryptostreemz | 🔄 create if needed |
| trafficstreemz_platform | trafficstreemz | 🔄 create if needed |
| affiliate_partnerships | monetization-specialist | ✅ |
| muncheye_intelligence | muncheye | 🔄 create if needed |
| content_audience | monetization-specialist, content-specialist | ✅ |
| real_estate_investing | real-estate-lead | ✅ |
| trading_desk | trading-desk | 🔄 create if needed |
| incubator | meghan | ✅ |

**Rule:** If `owner_agent` doesn't exist as a Hermes profile, create the profile before declaring system `live`.

---

## 6b. MANAGEMENT MODE — 3-Tier Ownership Model (Sep 2026)

`stream_tier` is maturity; `management_mode` is a NEW orthogonal dimension: HOW the stream runs.

| management_mode | ~count | Mechanism | Health owner |
|---|---|---|---|
| `algorithm_managed` | ~18 (all trading_desk: crypto/forex/options/commodities) | Code runs it — strategy_registry algos, bots, grid. Goal 15%/mo with hard drawdown caps. | **Lyra** — bot uptime, strategy drift, risk-param breach, price-feed health |
| `agent_owned` | ~81 | Domain agent operates (sales/outreach/content/negotiation). | Domain agent |
| `passive` | ~4 (`pf_*`: budget/networth/retirement/tax) | No operator — record data only. | (none) |

**Org hierarchy (locked):**
- **Meghan (CEO)** — revenue/sales accountability, final prioritization.
- **Altair (Sr VP)** — architecture: builds the algorithms, integrations, and data pipelines streams run on.
- **Monetization Manager (`monetization-specialist`, VP)** — OWNS all *potential* revenue streams: effectiveness analysis, partnerships, new-stream eval, monetization improvement. Analyzes ALL 3 modes, OPERATES only `agent_owned`.
- **Lyra** — health watchdog for `algorithm_managed` streams (extends her infra-watchdog role; her loop reads only `algorithm_managed` rows).

**Encoding:** add `management_mode` column (agent_owned | algorithm_managed | passive) + `algorithm_id` → strategy_registry on money_flow.

See `references/brian-crypto-trading-mandate.md` for the algorithm_managed trading-desk spec.

---

## 7. WORKSPACE MAPPING

`anythingllm_workspace_ids` on each stream MUST match actual AnythingLLM workspace slugs.

**GRANULARITY RULE (locked 2026-09-12):** map AnythingLLM workspaces at the **System** level (12 workspaces, one per `money_flow_systems.system_key`), NOT the Stream level (103 workspaces) and NOT the Group level. Do NOT create a per-stream workspace. Rationale:
- Each system already has exactly one owner agent → clean 1:1 workspace↔agent mapping.
- 103 per-stream workspaces recreate the empty-shell problem (99/103 streams are $0 with 0 docs) — you'd be creating ~90 empty vector stores.
- Streams stay separable INSIDE their system workspace via a strict `[stream_key] ` title prefix on every document (e.g. `[trading_desk_crypto_spot_long] My note`), so one workspace serves many streams without confusion.
- Plus ~6 non-income "activity" workspaces (agent-ecosystem, infrastructure-nodes, enrichment-pipeline, personal-finance, contactflowcrm, ecosystem-archive). Never delete stale/orphan content — quarantine to `ecosystem-archive`.

The concrete 12-system → workspace map + migration map lives in `/home/agents/workspace/anythingllm-workspace-organization-plan-2026-09-12.md` (SBOS goal 22). Reorganization is DESTRUCTIVE (rename/merge/drop + doc moves) — present the plan, get Brian's per-phase go, and snapshot SQLite + LanceDB first.

**Audit query (proven Sep 2026):**
```sql
-- slugs referenced in money_flow (flatten the array column)
SELECT DISTINCT unnest(anythingllm_workspace_ids) AS slug
FROM money_flow WHERE transaction_type = 'adjustment'
  AND anythingllm_workspace_ids IS NOT NULL
ORDER BY 1;
```
Cross-reference against the real AnythingLLM SQLite source of truth (NOT the PG registry table):
```bash
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT slug FROM workspaces ORDER BY slug;"
```

**Pitfalls:**
- **SQLite is authoritative, the PG registry is not.** `ecosystem_central.anythingllm_workspaces` held only 1 row while the real AnythingLLM had 22+ workspaces. Always diff against the `.db`, not the registry table.
- **Skin-system suffix mismatch.** `money_flow` commonly references a SHORT slug (`cryptostreemz`, `gotbackup`, `trafficstreemz`) while the actual workspace uses a full suffix (`cryptostreemz-mlm-skin`, `gotbackup-mlm-business`, `trafficstreemz-mlm-skin`). These are ghosts until the slug is corrected or the workspace aliased.
- **Orphan workspaces** (exist in SQLite but no stream references them) usually signal an unmapped product (e.g. Zilara, Gotta Have Traffic, AegeanVedaFlow) — add the stream, don't delete the workspace.
- **SQLite camelCase columns.** `workspace_documents` joins on `workspaceId` (camelCase), NOT `workspace_id`. Doc-count query: `SELECT w.slug, COUNT(wd.id) FROM workspaces w LEFT JOIN workspace_documents wd ON wd.workspaceId=w.id GROUP BY w.id;`
- Run this audit after ANY taxonomy change (new system, new skin, workspace rename).

See `references/workspace-slug-reconciliation.md` for the concrete Sep 2026 findings.

---

## 8. COMMON WORKFLOWS

### Add New Stream
1. Add category to CHECK constraint
2. Insert adjustment row with all fields
3. Assign to system + stream_group
4. Update views (auto-refreshed)
5. Verify in `vw_stream_performance`

### Add New System
1. INSERT into `money_flow_systems`
2. INSERT stream groups into `money_flow_stream_groups`
3. Add stream adjustment rows with system/group
4. Verify in `vw_system_rollup`

### Restructure Hierarchy
1. UPDATE `money_flow` set system/stream_group
2. UPDATE `money_flow_stream_groups` if groups change
3. UPDATE `money_flow_systems` if systems change
4. Refresh views

### Archive Dead Streams
```sql
UPDATE money_flow SET stream_tier = 'archived' 
WHERE category IN (...dead streams...);
ALTER TABLE money_flow DROP CONSTRAINT money_flow_stream_tier_check;
ALTER TABLE money_flow ADD CONSTRAINT money_flow_stream_tier_check
  CHECK (stream_tier = ANY (ARRAY['primary','secondary','support','pre-revenue','archived']));
```

---

## 9. DASHBOARD INTEGRATION

### Android Dashboard Tabs
| Tab | View | Refresh |
|-----|------|---------|
| Revenue Overview | `vw_system_rollup` | Daily cron snapshot |
| System Detail | `vw_system_performance WHERE system = ?` | On navigate |
| Stream Detail | `vw_stream_performance WHERE system = ?` | On navigate |

### Daily Snapshot Cron
```sql
CREATE TABLE money_flow_daily_snapshots (
  snap_date DATE, system_key TEXT, revenue NUMERIC, expenses NUMERIC,
  profit NUMERIC, pct_target NUMERIC, PRIMARY KEY (snap_date, system_key)
);

-- Cron job: INSERT INTO money_flow_daily_snapshots 
-- SELECT CURRENT_DATE, system, revenue, expenses, profit, pct_of_target FROM vw_system_rollup;
```

### AnythingLLM Workspace Sync (Aug 23 Lesson)
**Problem:** AnythingLLM API `/api/workspace/{slug}/documents` returns HTML (SPA), not JSON. The REST API requires proper auth headers and may need service restart after workspace creation.

**Working pattern:**
```bash
# Create workspace via API
curl -s -X POST -H "Authorization: Bearer anythingllm" -H "Content-Type: application/json" \
  -d '{"name":"Name","slug":"slug","vectorTag":"slug-'$(date +%s)'","openAiTemp":0.7,"openAiHistory":20,"chatProvider":"ollama","chatModel":"nvidia/nemotron-3-ultra-550b-a55b:free","topN":5,"chatMode":"chat","similarityThreshold":0.25}' \
  http://localhost:3001/api/workspaces

# Verify in SQLite (source of truth)
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT id, name, slug FROM workspaces;"
```

**Pitfall:** API may return 200 with HTML (SPA shell) even on success. Always verify in SQLite. Restart AnythingLLM service if new workspaces don't appear.

---

## 10. PITFALLS & LESSONS

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| Ghost workspaces | `anythingllm_workspace_ids` references non-existent slugs | Audit after every taxonomy change |
| Missing CHECK values | INSERT fails on valid stream | Always include legacy keys in constraint array |
| Orphaned streams | `system` or `stream_group` NULL | Backfill immediately after bulk changes |
| Tier constraint violation | Can't insert `pre-revenue` | Add tier to `money_flow_stream_tier_check` first |
| Owner agent missing | Dashboard shows "unknown agent" | Create Hermes profile before system goes live |
| Target = 0 | Division by zero in pct_of_target | Use `NULLIF(target, 0)` in views |
| View stale | Old data in dashboard | Views are live; check underlying table |

### Skin Marketing System Profile Creation (Aug 23 Pattern)

When a new skin marketing system agent is needed (CryptoStreemz, TrafficStreemz, etc.), create the full Hermes profile:

**1. Directory structure:**
```bash
mkdir -p /home/successbrian/.hermes/profiles/{agent-name}/{cron,skills,scripts,logs,memories,dreams,outbox,data,state,cache}
```

**2. SOUL.md — must include:**
- Identity as "Skin Marketing System Operator"
- Products: Setup fee + monthly license + volume discounts
- Target audience: MLM/affiliate leaders wanting branded presence
- Core responsibilities: Acquire, Onboard, Retain, Expand, Report
- How to find users (specific channels)
- Key systems owned (money_flow system, AnythingLLM workspaces, Postgres tables, N8N workflows)
- Reporting chain (Owner, Infra, Sales support, Content, A2A)
- Rules (recurring revenue, SLA, compliance, churn target)

**3. config.yaml — must include:**
- Unique gateway port (18088, 18089, 18090, 18091...)
- A2A hub_url pointing to main hub (18087)
- Database tables including system-specific tables (skins, skin_customers, skin_billing, traffic_skins, traffic_rotator_logs)
- AnythingLLM workspaces matching actual slugs
- Skills: dealsdesk-income-streams, skin-marketing-system, plus system-specific

**4. Port assignment convention:**
| Agent | Port |
|-------|------|
| cryptostreemz | 18088 |
| trafficstreemz | 18089 |
| muncheye | 18090 |
| trading-desk | 18091 |

**5. Verify:**
```bash
# YAML validation
python3 -c "import yaml; yaml.safe_load(open('config.yaml'))"

# Hermes config check
hermes config check --profile {agent-name}

# Profile listed
hermes profile list | grep {agent-name}
```

**6. AnythingLLM workspace:** Create via API, verify in SQLite, restart service if needed.

### Skin Marketing Systems as Separate Systems (Aug 23 Architecture Decision)

**Decision:** Each skin marketing platform (CryptoStreemz, TrafficStreemz) gets its OWN system in the taxonomy, not grouped under a shared "skin_marketing" system.

**Rationale:**
- Different target audiences (crypto/MLM vs traffic/lead gen)
- Different agents (cryptostreemz vs trafficstreemz) 
- Different pricing, onboarding SLA (14-day vs 7-day), traffic quality requirements
- Different workspaces (cryptostreemz vs trafficstreemz)
- Different growth levers (volume overrides vs traffic quality)

**Pattern for new skin systems:**
1. Create `money_flow_systems` entry with `owner_agent` = dedicated skin agent profile
2. Create 3 stream groups: `affiliate`, `subscriptions`, `skin_licensing`
3. Add reference rows for each stream with `system` and `stream_group` set
4. Create dedicated Hermes profile for the skin agent
5. Create matching AnythingLLM workspace

**System rollup query now correctly shows both skin systems separately:**
```sql
SELECT * FROM vw_system_rollup WHERE system IN ('cryptostreemz_platform', 'trafficstreemz_platform');
```

### Progressive Identity Verification Framework (Aug 23)

**Philosophy:** Trust accumulates over time. Each interaction adds evidence. No single checkpoint is perfect — the **pattern across checkpoints** is what matters.

#### 4-Stage Verification Journey

| Stage | Phase | Trust Score | Key Evidence |
|-------|-------|-------------|--------------|
| 1 | Lead Capture (0-1 day) | 0-25 | Email verify, IP/subnet, fingerprint, domain reputation |
| 2 | Engagement (1-30 days) | 25-50 | Phone OTP, Social auth, Behavioral signals |
| 3 | Conversion (Payment/Join) | 50-75 | Stripe Identity KYC, TOTP, Payment verified |
| 4 | Mature Account (30+ days) | 75-100 | Document verify, Video call, Ongoing monitor |

#### Evidence Weights (25 Types Across 4 Stages)

| Evidence Type | Weight | Stage | Manual? |
|--------------|--------|-------|---------|
| email_verified | 10 | 1 | No |
| email_domain_reputation | 5 | 1 | No |
| ip_subnet_clean | 5 | 1 | No |
| device_fingerprint_new | 5 | 1 | No |
| no_crossref_match | 5 | 1 | No |
| phone_otp_verified | 15 | 2 | No |
| social_google_verified | 10 | 2 | No |
| social_facebook_verified | 8 | 2 | No |
| social_linkedin_verified | 8 | 2 | No |
| email_click_engagement | 3 | 2 | No |
| video_watched | 2 | 2 | No |
| webinar_attended | 5 | 2 | No |
| stripe_identity_verified | 30 | 3 | No |
| totp_enabled | 15 | 3 | No |
| payment_method_verified | 10 | 3 | No |
| mlm_enrollment_verified | 10 | 3 | Yes |
| document_verified | 10 | 4 | Yes |
| video_call_completed | 10 | 4 | Yes |
| consistent_behavior_30d | 10 | 4 | No |
| referral_generated | 5 | 4 | No |

#### Database Schema

```sql
-- Core identities table
identities (
  id UUID PK, email, phone, stripe_customer_id, google_sub, facebook_id UNIQUE,
  trust_score INTEGER DEFAULT 0,
  trust_tier TEXT CHECK (unverified|basic|verified|high_trust|maximum),
  verification_methods TEXT[],
  first_affiliate_id TEXT,           -- immutable after first conversion
  affiliate_window_ends_at TIMESTAMPTZ,
  affiliate_queue JSONB DEFAULT '[]',
  current_affiliate_id GENERATED ALWAYS AS (cascade logic) STORED,
  sponsor_locked BOOLEAN DEFAULT FALSE,
  risk_flags JSONB, manual_review_required BOOLEAN
)

-- Append-only evidence log
identity_evidence (
  id UUID PK, identity_id FK, evidence_type, weight INTEGER,
  metadata JSONB, source_system, created_at,
  UNIQUE(identity_id, evidence_type, created_at)
)

-- Evidence weights reference
evidence_weights (evidence_type PK, weight, stage 1-4, description, requires_manual)

-- Trigger: AFTER INSERT ON identity_evidence → UPDATE identities SET trust_score = SUM(weight), trust_tier = CASE...
```

#### Per-System Verification Requirements

| System | Stage 1 | Stage 2 | Stage 3 | Stage 4 |
|--------|---------|---------|---------|---------|
| TrafficStreemz | Email, IP, fingerprint | Phone OTP, Google auth | Stripe Identity | TOTP |
| CryptoStreemz | Email, IP, fingerprint | Social auth, engagement | TOTP (withdrawals) | Document |
| ContactFlowCRM | Email, IP, fingerprint | Phone OTP, Google auth | Stripe Identity + TOTP | Video call |
| GotBackup/Oliabo | Email, IP, fingerprint | Phone OTP, sponsor verify | Stripe Identity + KYC docs | Annual re-verify |
| Trading Desk | Email, IP, fingerprint | Phone OTP, TOTP | Stripe Identity + source of funds | Quarterly audit |

---

### Unified Lead Capture Ingestion System (Aug 23)

**Architecture:** Single ingestion endpoint → deduplication → identity resolution → affiliate cascade → touchpoint logging → evidence creation.

#### Database Schema

```sql
lead_captures (
  id UUID PK, identity_id FK,
  email, first_name, last_name, full_name, phone, phones[],
  first_source_system, first_source_page, first_campaign_id, first_affiliate_id, first_touch_at,
  current_affiliate_id, affiliate_window_ends_at, affiliate_queue JSONB,
  touchpoints JSONB[], assigned_systems[], status,
  ip, user_agent, fingerprint, referrer, utm_*
)

-- Trigger: AFTER INSERT → compute trust_score from evidence
```

#### Ingestion Contract (All Platforms POST Here)

```json
POST /api/v1/leads/capture
{
  "email": "john@example.com",
  "source_system": "trafficstreemz",
  "source_page": "trial_signup_v1",
  "campaign_id": "trafficstreemz_90day_aug2026",
  "first_name": "John", "last_name": "Smith", "full_name": "John Smith",
  "phone": "+15551234567",
  "affiliate_id": "aff_123", "downline_id": "dl_456",
  "utm_source": "youtube", "utm_medium": "video_cta",
  "ip": "192.168.1.1", "user_agent": "...", "fingerprint": "fp_abc123"
}
```

**Source System Values:** Exact `system_key` from `money_flow_systems` (e.g., `trafficstreemz`, `cryptostreemz`, `contactflowcrm`, `gotbackup`, `oliabo`, `real_estate`, `trading_desk`, `affiliate_partnerships`, `muncheye`, `content_audience`, `hardware_ecosystem`, `ai_appliance_stack`, `incubator`).

**Source Page Convention:** `{system}_{offer}_{version}` → `trafficstreemz_trial_v1`, `cryptostreemz_free_v1`, `cfcrm_demo_v1`.

#### Deduplication & Attribution Logic

| Scenario | Action |
|----------|--------|
| Same email, new source_page | Merge touchpoints, keep original `created_at` |
| Same email, new affiliate_id | **First-touch** — original affiliate gets credit |
| Same email, new system | Merge: add system to `assigned_systems[]`, trigger cross-sell |
| Same email, new phone | Keep both phones in `phones[]` |
| Affiliate cascade | First-touch (90 days) → Next affiliate (90 days) → Brian (permanent) |

#### Implementation Functions

```sql
-- Resolve or create identity
resolve_identity(email, phone, first_name, last_name, full_name, fingerprint, ip, ua) → UUID

-- Main ingestion endpoint
ingest_lead_capture(email, first_name, last_name, full_name, phone,
  source_system, source_page, campaign_id, affiliate_id,
  ip, user_agent, fingerprint, referrer, utm_*) 
  RETURNS (lead_id, identity_id, deduped, message)
```

---

### Shared CFCRM Trial Engine (Aug 23 Architecture Decision)

**Decision:** Both TrafficStreemz and CryptoStreemz provision 90-day ContactFlowCRM trials. The trial provisioning logic is a **shared service** owned by the ContactFlowCRM agent.

```
┌─────────────────────────────────────────────────────────────┐
│                 CFCRM Trial Provisioning                    │
│  (Single N8N workflow / Python service / DB function)      │
├─────────────────────────────────────────────────────────────┤
│  Input: system (trafficstreemz|cryptostreemz), user_id     │
│  Output: CFCRM account, lead page, trial expiry (90 days)  │
│  Called by: TrafficStreemz agent, CryptoStreemz agent      │
└─────────────────────────────────────────────────────────────┘
```

#### CFCRM Tables (Shared by Both Systems)

| Table | Purpose |
|-------|---------|
| `cfcrm_accounts` | Core account (user_id, system, email, plan, status) |
| `cfcrm_trials` | Trial state machine (started_at, ends_at, trial_status, conversion_tier) |
| `cfcrm_lead_pages` | Personal lead capture pages (url, funnel_template, leads_captured) |
| `cfcrm_video_summaries` | Video processing queue (video_url, status, report_markdown, monthly_quota_used) |
| `cfcrm_pipelines` | Pipeline stages per user (contact_id, stage, tags, owner_agent) |
| `cfcrm_team_tracking` | Downline/duplication view (downline_user_id, relationship, metrics_json) |
| `cfcrm_compliance` | Compliance reports (report_type, status, findings_json, severity) |

#### Key Distinction — Entry Models

| System | Entry Model |
|--------|-------------|
| TrafficStreemz | Free 90-day membership **requires** paid prerequisites: GHT ($25-125/mo) + GotBackup ($10/mo). No standalone free entry. |
| CryptoStreemz | **Completely free option** — no prerequisite payments. True freemium. |

---

### Anti-Gaming / Anti-Fraud Layers (Aug 23)

**Mandatory v1 (5 layers, ~11 hours):**

| Layer | Implementation | Effort |
|-------|---------------|--------|
| 1. IP + /24 subnet tracking | Middleware on ingestion endpoint. Store `ip`, `ip_subnet`, `is_vpn`, `is_datacenter`. Flag but don't block. | 1 hour |
| 2. Email domain reputation | Block disposable domains, flag free providers, reject role prefixes (info@, admin@). | 2 hours |
| 3. Cross-reference existing leads | On ingest: query by `phone`, `ip_subnet`, `fingerprint`, `name+zip`. If match → merge, **preserve original affiliate attribution**. | 3 hours |
| 4. Sponsor lock (hard) | DB constraint: `first_affiliate_id` immutable after first conversion. Override requires `manual_override_by = 'brian'` + audit log. | 1 hour |
| 5. Phone verification at conversion | **Option B** — only at conversion (trial start, paid signup, enrollment). Send OTP via SMS/WhatsApp. Required before `converted_at` is set. | 4 hours |

**Defer to v2:** Device fingerprint (JS), browser fingerprint, velocity/behavioral, VPN/proxy detection.

**Phone Verification: Option B (At Conversion Only)** — higher lead capture conversion, verify when they actually commit.

**Systeme.io / FlexiFunnels:** Accept lower fidelity (IP + user_agent from webhook). Don't build redirect architecture yet.

---

### AnythingLLM Workspace Creation Pitfalls (Aug 23)

**Problem:** AnythingLLM API `/api/workspace/{slug}/documents` returns HTML (SPA), not JSON. The REST API requires proper auth headers and may need service restart after workspace creation.

**Working Pattern:**
```bash
# Create workspace via API
curl -s -X POST -H "Authorization: Bearer anythingllm" -H "Content-Type: application/json" \
  -d '{"name":"Name","slug":"slug","vectorTag":"slug-'$(date +%s)'","openAiTemp":0.7,"openAiHistory":20,"chatProvider":"ollama","chatModel":"nvidia/nemotron-3-ultra-550b-a55b:free","topN":5,"chatMode":"chat","similarityThreshold":0.25}' \
  http://localhost:3001/api/workspaces

# Verify in SQLite (source of truth)
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT id, name, slug FROM workspaces;"
```

**Pitfall:** API may return 200 with HTML (SPA shell) even on success. Always verify in SQLite. Restart AnythingLLM service if new workspaces don't appear.

---

### ContactFlowCRM Agent Profile Creation (Aug 23)

Created `contactflowcrm` Hermes profile with:
- SOUL.md: Manager for 3 specialists (Coder, QA, Marketing Researcher), owns CFCRM trial engine
- config.yaml: Gateway port 18086, A2A hub, CFCRM tables, skills
- Verified: `hermes profile list` shows registered, `hermes config check` passes

### Shared CFCRM Trial Engine (Aug 23 Architecture Decision)

**Decision:** Both TrafficStreemz and CryptoStreemz provision 90-day ContactFlowCRM trials. The trial provisioning logic is a **shared service** owned by the ContactFlowCRM agent.

```
┌─────────────────────────────────────────────────────────────┐
│                 CFCRM Trial Provisioning                    │
│  (Single N8N workflow / Python service / DB function)      │
├─────────────────────────────────────────────────────────────┤
│  Input: system (trafficstreemz|cryptostreemz), user_id     │
│  Output: CFCRM account, lead page, trial expiry (90 days)  │
│  Called by: TrafficStreemz agent, CryptoStreemz agent      │
└─────────────────────────────────────────────────────────────┘
```

**CFCRM Tables (shared by both systems):**
- `cfcrm_accounts` — Core account (user_id, system, email, plan, status)
- `cfcrm_trials` — Trial state machine (started_at, ends_at, trial_status, conversion_tier)
- `cfcrm_lead_pages` — Personal lead capture pages (url, funnel_template, leads_captured)
- `cfcrm_video_summaries` — Video processing queue (video_url, status, report_markdown, monthly_quota_used)
- `cfcrm_pipelines` — Pipeline stages per user (contact_id, stage, tags, owner_agent)
- `cfcrm_team_tracking` — Downline/duplication view (downline_user_id, relationship, metrics_json)
- `cfcrm_compliance` — Compliance reports (report_type, status, findings_json, severity)

**Key Distinction — TrafficStreemz vs CryptoStreemz Entry Models:**
| System | Entry Model |
|--------|-------------|
| TrafficStreemz | Free 90-day membership **requires** paid prerequisites: GHT ($25-125/mo) + GotBackup ($10/mo). No standalone free entry. |
| CryptoStreemz | **Completely free option** — no prerequisite payments. True freemium. |

**CFCRM Tables Created (Aug 23):**
```sql
-- Created 7 tables with indexes and grants to successbrian:
-- cfcrm_accounts, cfcrm_trials, cfcrm_lead_pages, cfcrm_video_summaries,
-- cfcrm_pipelines, cfcrm_team_tracking, cfcrm_compliance
```

### Universal Lead Capture Ingestion Contract (Aug 23)

All lead capture pages (Systeme.io, FlexiFunnels, vibe-coded) POST to a unified endpoint:

```
POST https://YOUR_DOMAIN/api/v1/leads/capture
Content-Type: application/json
```

**Required Fields (Every Page Must Send):**
```json
{
  "email": "john@example.com",           // REQUIRED - primary key
  "source_system": "trafficstreemz",     // REQUIRED - which system owns this lead
  "source_page": "trial_signup_v1",      // REQUIRED - your page template name
  "campaign_id": "trafficstreemz_90day", // REQUIRED - campaign for attribution
  
  // Optional but HIGHLY RECOMMENDED
  "first_name": "John",
  "last_name": "Smith", 
  "full_name": "John Smith",             // alternative to first+last
  "phone": "+155****4567",
  
  // Attribution (capture from URL params)
  "affiliate_id": "aff_123",
  "downline_id": "dl_456",
  "utm_source": "youtube",
  "utm_medium": "video_cta", 
  "utm_campaign": "trafficstreemz_aug2026",
  "utm_content": "crypto_webinar_cta",
  "referrer": "https://youtube.com/watch?v=...",
  
  // Technical (auto-captured)
  "ip": "192.168.1.1",
  "user_agent": "Mozilla/5.0...",
  "fingerprint": "fp_abc123"
}
```

**Source System Values:** Use exact `system_key` from `money_flow_systems` (e.g., `trafficstreemz`, `cryptostreemz`, `contactflowcrm`, `gotbackup`, `oliabo`, `real_estate`, `trading_desk`, `affiliate_partnerships`, `muncheye`, `content_audience`, `hardware_ecosystem`, `ai_appliance_stack`, `incubator`).

**Source Page Naming Convention:** `{system}_{offer}_{version}` → `trafficstreemz_trial_v1`, `cryptostreemz_free_v1`, `cfcrm_demo_v1`.

### AnythingLLM Workspace Creation Pitfalls (Aug 23)

**Problem:** AnythingLLM API `/api/workspace/{slug}/documents` returns HTML (SPA), not JSON. The REST API requires proper auth headers and may need service restart after workspace creation.

**Working pattern:**
```bash
# Create workspace via API
curl -s -X POST -H "Authorization: Bearer anythingllm" -H "Content-Type: application/json" \
  -d '{"name":"Name","slug":"slug","vectorTag":"slug-'$(date +%s)'","openAiTemp":0.7,"openAiHistory":20,"chatProvider":"ollama","chatModel":"nvidia/nemotron-3-ultra-550b-a55b:free","topN":5,"chatMode":"chat","similarityThreshold":0.25}' \
  http://localhost:3001/api/workspaces

# Verify in SQLite (source of truth)
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT id, name, slug FROM workspaces;"
```

**Pitfall:** API may return 200 with HTML (SPA shell) even on success. Always verify in SQLite. Restart AnythingLLM service if new workspaces don't appear.

---

## 11. TEMPLATES & REFERENCES

See `references/` directory for:
- `marketing-orchestration-models.md` — how HubSpot/Marketo/n8n/LangGraph/CrewAI model campaign→channel→audience (graph not tree), Sep 2026
- `gate-based-priority.md` — WSJF / Cost of Delay / TRL / ToC; priority derived from gates, not hand-set, Sep 2026
- `taxonomy-design-principles.md` — why 3 levels, not 2 or 4
- `stream-naming-conventions.md` — snake_case, prefixes, suffixes
- `migration-checklist.md` — steps for schema evolution
- `workspace-audit-sql.md` — copy-paste audit queries
- `cfcrm-tables.sql` — CFCRM trial engine tables (7 tables, Aug 23)
- `unified-lead-capture-contract.md` — unified ingestion contract with deduplication, affiliate cascade, evidence weights (Aug 23)

See `templates/` for:
- `stream-adjustment-row.sql` — parameterized INSERT template
- `system-registry.sql` — system + groups bootstrap

See `scripts/` for:
- `audit_workspaces.py` — cross-checks money_flow vs AnythingLLM
- `generate_views.sql` — rebuilds all rollup views
- `daily_snapshot.py` — daily revenue snapshot cron (runs 12:05 AM)