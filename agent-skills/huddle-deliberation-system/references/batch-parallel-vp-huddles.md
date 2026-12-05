# Batch Parallel One-on-One VP Huddles via delegate_task

**Added:** Aug 8, 2026 — Altair  
**Context:** Brian asked for one-on-one huddles with ALL VPs simultaneously, run in background with results reported as they finish.

## When to Use This Mode

Brian says: "run one on one huddles with all VP's" — he wants parallel huddles, not interactive or council-style. Use when:
- Brian wants comprehensive VP coverage in one command
- He's present but doesn't want to drive each huddle interactively
- Results can arrive asynchronously as batches complete

## Flow

1. **Query VP roster** — Read `VP_PERSONAS` from `/home/successbrian/scripts/auto_huddle.py`
2. **Analyze each domain** — For each VP, gather current ecosystem state relevant to their domain (query DB, check services, review recent deep-dive findings)
3. **Set Altair's proposed agenda** — 3 items per VP, domain-specific, grounded in real data
4. **Fire parallel batches** — `delegate_task` with max 3 concurrent (limited by `delegation.max_concurrent_children`). Batch them 3 at a time.
5. **Each subagent role-plays both sides:**
   - States Altair's proposed agenda
   - Role-plays the VP responding with counter-agenda/counter-points
   - Deliberates each item to consensus or clear disagreement
   - Outputs structured report: merged agenda, decisions, action items with owners, items needing Brian's decision

## Subagent Prompt Template

```
Run a one-on-one huddle between Altair (VP Infrastructure) and {VP_NAME} ({VP_ROLE}).

CONTEXT: {date, time, recent ecosystem state relevant to this VP's domain}

ALTAIR'S PROPOSED AGENDA:
1. {item 1}
2. {item 2}  
3. {item 3}

HUDDLE FLOW:
1. State Altair's proposed agenda
2. Role-play {VP_NAME} responding with their own agenda additions/counter-points
3. Deliberate each agenda item to consensus or clear disagreement
4. Output: Structured huddle report with final merged agenda, key decisions, action items with owners, and any items needing Brian's decision

{domain-specific instructions — query DB, check services, use real data}
```

## Key Constraints

- **3 concurrent max** — `delegate_task` enforces this. Fire batch 1 (3 VPs), wait for dispatch confirmation, fire batch 2, etc.
- **Subagents are one-shot** — they can't ask clarifying questions. Give them everything in the context.
- **Role-playing quality depends on persona detail** — include VP's personality, expertise, and prompt_prefix from `VP_PERSONAS`.
- **Real data matters** — instruct subagents to query postgres, systemctl, etc. for live state. Don't let them hallucinate.

## VP Roster (from auto_huddle.py VP_PERSONAS)

| Key | Name | Role |
|-----|------|------|
| dealsdesk | DealsDesk | VP of Deals & Pricing |
| lyra | Lyra | VP of Infrastructure Watchdog |
| mavity | Mavity | VP of Node Zero Operations |
| enrichment-specialist | Enrichment Specialist | VP of Lead Enrichment |
| gotbackup | Got Backup Lead | VP of MLM Operations |
| onetrade | OneTrade | VP of Crypto Trading |
| real-estate-lead | Real Estate Lead | VP of Real Estate |
| monetization-specialist | Monetization Specialist | VP of Revenue Strategy |
| vera | Vera | VP of Verification & Enrichment |

## Example Session (Aug 8, 2026)

9 VPs across 3 batches:
- Batch 1: DealsDesk, Lyra, Mavity (`deleg_bde023d2`)
- Batch 2: Enrichment Specialist, Got Backup Lead, OneTrade (`deleg_5b499046`)
- Batch 3: Real Estate Lead, Monetization Specialist, Vera (`deleg_94c49487`)

Each batch runs in parallel; results return as a single consolidated message per batch.
