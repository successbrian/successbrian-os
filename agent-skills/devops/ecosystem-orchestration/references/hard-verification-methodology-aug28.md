# Hard Verification Methodology — Aug 28, 2026 Session

## The Problem
Agent dreams and knowledge_bridge messages contain many claims that are **not verified against actual database state**. This session did a comprehensive hard verification across 5 databases (ecosystem_central, people_unified, leads_db, anythingllm, altair) and found **~50% of critical claims were false or exaggerated**.

## Verification Method

### 1. Multi-Database Direct Query
Never trust aggregated metrics tables. Query the **source tables** directly:

```python
# People pipeline reality
SELECT COUNT(*) FROM people.people                    -- 209M total
SELECT COUNT(*) FROM people.people WHERE primary_email IS NOT NULL  -- 626K (0.3%)
SELECT COUNT(*) FROM people.people WHERE source = 'msv_relative'    -- 4.9M, only 4 with email

# MSV tasks reality (NOT pipeline_throughput table)
SELECT COUNT(*) FROM people.tasks WHERE task_type = 'msv_lookup' AND status IN ('completed','done') AND completed_at >= NOW() - INTERVAL '24 hours'  -- 0!
SELECT COUNT(*) FROM people.tasks WHERE task_type = 'msv_enrich' AND status IN ('completed','done') AND completed_at >= NOW() - INTERVAL '24 hours'  -- 12,686

# Revenue reality
SELECT category, amount, description, date FROM money_flow WHERE transaction_type='income' AND amount > 0
```

### 2. Cross-Check Metric Tables vs Source Tables
The `pipeline_throughput` table showed `msv_lookup: 484/h, on_track=False` but actual `people.tasks` showed **0 completions in 24h**. The metric table was stale/fake.

### 3. Check Multiple Schemas
Data lives in different schemas/databases:
- `ecosystem_central` — goals, projects, money_flow, pipeline_throughput, marketplace
- `people_unified` — people.people (209M), people.tasks, lead_scraper.*
- `leads_db` — public.leads (8,777), successbrian_outbox
- `anythingllm` — api_keys, workspaces
- `altair` — agent_dreams, knowledge_bridge

## Key Findings (Aug 28, 2026)

| Claim in Agent Dreams | Verified Reality | Status |
|----------------------|------------------|--------|
| MSV lookup: 484/h | **0 completions/24h** | ❌ FALSE |
| MSV enrich: 378 today | **12,686/24h** | ⚠️ UNDERCOUNTED |
| mavity_msv: 8,556 emails/24h | lead_scraper.emails = **19 rows total** | ❌ FALSE |
| 9.67 emails/person | msv_relative: **4/4.9M have email** | ❌ FALSE |
| Holehe: 510K gap | dealsdesk queues: **147 + 95** | ❌ FALSE |
| 4 nodes deployed | **6 active nodes** | ⚠️ UNDERCOUNTED |
| 1 real flip ever | **1 real flip** (RX 5700 XT $80) | ✅ TRUE |
| 2 revenue streams | **7 income transactions in August** | ⚠️ PARTIAL |
| 1,737 projects | **1,747** (1,716 active) | ✅ CLOSE |
| 209M people, 0.3% email | **209,463,115 / 626,808 (0.3%)** | ✅ TRUE |

## Pattern: Agent Dreams Are Aspirational, Not Factual

Agent dreams reflect what agents *think* is happening or *want* to be happening. The pipeline_throughput table appears to be a "desired state" metric, not actual throughput.

**Rule**: Always verify against source tables before making decisions or creating projects.

## Verification Checklist for Future Sessions

Before accepting any critical claim from agent communications:

- [ ] Query the actual source table (not aggregated metric table)
- [ ] Check multiple databases if data is sharded
- [ ] Verify timestamps — is the data current?
- [ ] Check row counts, not just "table exists"
- [ ] Look for "frozen" timestamps (e.g., last_scraped = NULL, completed_at old)
- [ ] Cross-reference with money_flow for revenue claims
- [ ] Check procurement_orders for "stuck capital" claims

## Script Template for Hard Verification

```python
# hard_verify.py — run at session start
import psycopg2

DBs = {
    "ec": "ecosystem_central",
    "pu": "people_unified", 
    "ld": "leads_db",
    "al": "anythingllm"
}

# 1. People pipeline
# 2. MSV tasks (enrich + lookup)
# 3. Revenue (money_flow)
# 4. Hardware (owned_hardware, inv_builds, flip_sales)
# 5. Content (content_ideas, content_queue)
# 6. Procurement (procurement_orders)
# 7. AnythingLLM (api_keys, workspaces)
```

## Outcome: 10 Upgrade Projects Created with Verified Reality

All 10 UPGRADE projects now reference verified data, not agent dreams:

1. UPGRADE-1: MSV Lookup DEAD (0/24h) — critical
2. UPGRADE-2: Email Pipeline — 626K emails, 209M people
3. UPGRADE-3: Data Quality — FEC donors 183M useless
4. UPGRADE-4: Content Engine — 0 posts, 83 ideas
5. UPGRADE-5: HW Flipping — 1 real flip ($80)
6. UPGRADE-6: Node Deployment — 6 active, 9 planned
7. UPGRADE-7: Revenue Activation — 7 Aug transactions
8. UPGRADE-8: AnythingLLM Doc Upload — 4 keys exist
9. UPGRADE-9: DB Cleanup — 1,747 projects
10. UPGRADE-10: Social/TechTracker — unverified

## References
- Session transcript: this conversation
- Verification queries executed: 50+ direct SQL queries across 5 databases
- Audit file: `/home/successbrian/workspace/sbOS-2.0-audit.md` (original, now superseded by verified findings)