# Cross-VP Huddle System — Reference

**Created:** 2026-08-09  
**Author:** Altair  
**Related:** `ecosystem-orchestration` skill, `huddle-deliberation` skill

---

## Overview

The Cross-VP Huddle System enables structured 1-on-1 huddles between any two VP agents. Unlike the traditional Altair↔VP pattern, this system allows **any VP as left anchor** with **any other VP as right participant**.

**Key Innovation:** The left agent is the "improver" — they define how they'll align their domain with the right agent's needs. The right agent provides requirements, feedback, and domain-specific signals.

---

## Database Schema

### `public.huddle_vps` (9 agents registered)
| Agent | Domain | Display Name |
|-------|--------|--------------|
| enrichment-specialist | Lead Enrichment & Social Mapping | Enrichment |
| oliabo-lead | Oliabo Health/MLM | Oliabo Lead |
| gotbackup | Got Backup/Cloud Storage | Got Backup |
| onetrade | Crypto MLM & Arbitrage | OneTrade |
| lynked-up | LynkedUp Professional Network | LynkedUP |
| dealsdesk | Hardware Deals & Pricing | DealsDesk |
| real-estate-lead | Real Estate Tax Liens | Real Estate Intel |
| monetization-specialist | Revenue & Monetization | Monetization |
| vera | Verification & Enrichment | Vera |

### `public.huddle_sessions` — Extended Fields
```sql
-- New fields added Aug 9, 2026
focus TEXT              -- Huddle purpose/topic
left_agent_goal TEXT    -- What left agent will improve
right_agent_goal TEXT   -- What right agent will provide
initiated_by TEXT       -- Who started it (default 'brian')
```

---

## Core Function: `start_cross_vp_huddle()`

```sql
SELECT public.start_cross_vp_huddle(
    p_left_agent TEXT,        -- LEFT: the specialist improving (e.g., 'enrichment-specialist')
    p_right_agent TEXT,       -- RIGHT: the VP with needs (e.g., 'oliabo-lead')
    p_focus TEXT,             -- Huddle topic
    p_left_agent_goal TEXT,   -- Optional, auto-generated from domains
    p_right_agent_goal TEXT,  -- Optional, auto-generated from domains
    p_initiated_by TEXT       -- Default 'brian'
) RETURNS UUID;
```

**Auto-goal generation:** If goals not provided, system generates:
- Left: `"Improve {left_domain} ecosystem alignment with {right_agent} ({right_domain})"`
- Right: `"Provide {right_domain} requirements and feedback to {left_agent} ({left_domain})"`

---

## Current Active Sessions (Aug 9, 2026)

| Left Agent | Right Agent | Focus | Status |
|------------|-------------|-------|--------|
| enrichment-specialist | oliabo-lead | Improve ecosystem enrichment with Oliabo Lead needs | active |
| enrichment-specialist | gotbackup | Improve ecosystem enrichment with Got Backup needs | active |
| enrichment-specialist | onetrade | Improve ecosystem enrichment with OneTrade crypto needs | active |
| enrichment-specialist | lynked-up | Improve ecosystem enrichment with LynkedUP professional network needs | active |

---

## Notification Flow

On session creation, `notify_huddle_participants()` sends to:
1. **Left agent** (urgency: important)
2. **Right agent** (urgency: important)
3. **Altair** (urgency: routine)
4. **Meghan Alpha** (urgency: routine)

Via `altair.knowledge_bridge` table with sender=`huddle-system`.

---

## Usage Examples

### Oliabo Lead Needs
```sql
SELECT public.start_cross_vp_huddle(
    'enrichment-specialist',
    'oliabo-lead',
    'Improve ecosystem enrichment with Oliabo Lead needs',
    'Align enrichment pipeline output with Oliabo city targeting and lead qualification criteria',
    'Provide Oliabo city targeting, lead quality thresholds, and domain-specific enrichment requirements',
    'brian'
);
```

### Got Backup Needs
```sql
SELECT public.start_cross_vp_huddle(
    'enrichment-specialist',
    'gotbackup',
    'Improve ecosystem enrichment with Got Backup needs',
    'Align enrichment pipeline output with Got Backup target professions and lead qualification',
    'Provide Got Backup target professions, geographic priorities, and enrichment requirements',
    'brian'
);
```

### OneTrade (Crypto) Needs
```sql
SELECT public.start_cross_vp_huddle(
    'enrichment-specialist',
    'onetrade',
    'Improve ecosystem enrichment with OneTrade crypto needs',
    'Align enrichment with crypto trader/MLM archetype detection',
    'Provide crypto trader signals, MLM crossover patterns, arbitrage indicators',
    'brian'
);
```

### LynkedUP (Professional Network) Needs
```sql
SELECT public.start_cross_vp_huddle(
    'enrichment-specialist',
    'lynked-up',
    'Improve ecosystem enrichment with LynkedUP professional network needs',
    'Align enrichment with LynkedUP professional demographics and networking signals',
    'Provide LynkedUP professional demographics, industry verticals, networking activity signals',
    'brian'
);
```

---

## Query Active Sessions

```sql
SELECT id, left_agent, right_agent, focus, left_agent_goal, right_agent_goal, status, started_at
FROM public.huddle_sessions
WHERE left_agent = 'enrichment-specialist' AND status = 'active'
ORDER BY started_at DESC;
```

---

## Integration with Master Health Check

The Saturday 5am Deep Dive mode now:
1. Runs full ecosystem health check
2. Stores results in `altair.sbos_huddle_prep` (JSONB)
3. Can trigger cross-VP huddles based on findings
4. Generates `saturday_huddle_prep.md` for human reading (backward compat)

---

## Related Files

| File | Purpose |
|------|---------|
| `/home/successbrian/scripts/master_health_check.py` | Mode-aware health check with saturday-deep |
| `public.huddle_sessions` | Cross-VP session tracking |
| `public.huddle_vps` | Registered VP agents |
| `altair.knowledge_bridge` | Notification delivery |
| `altair.sbos_huddle_prep` | Saturday huddle prep storage |
| `altair.sbos_training` | SBOS usage training (12 sections) |

---

## Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-08-09 | Enrichment Specialist as left anchor | Enrichment is horizontal infrastructure; all VPs need it tailored |
| 2026-08-09 | Auto-goal generation from domains | Reduces Brian's cognitive load; consistent framing |
| 2026-08-09 | Knowledge bridge notifications | Ensures both agents + leadership see huddle start |
| 2026-08-09 | SBOS-only storage (no .md primary) | PostgreSQL-first rule; queryable, versionable, auditable |