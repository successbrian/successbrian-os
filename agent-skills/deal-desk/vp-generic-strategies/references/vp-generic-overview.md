# VP Generic Strategies — Quick Start

## The 18 Principles (One-Liners)

| # | Principle | One-Liner |
|---|-----------|-----------|
| 1 | Verification-First | Never trust without data |
| 2 | Iteration as a Feature | Each pass improves precision |
| 3 | Priority Splitting | Allocate by impact, not urgency |
| 4 | Cron-Based Operations | Scheduled beats reactive |
| 5 | Pre-Flight Checks | Check before acting |
| 6 | Heartbeat Pattern | Never return empty heartbeat |
| 7 | Gap Scanning | Systematic coverage beats random |
| 8 | Database-First | State in DB, not files |
| 9 | A2A Communication | Agents talk through the hub |
| 10 | 10% Threshold | Below threshold is noise |
| 11 | Self-Repair Pipelines | Fix yourself before reporting |
| 12 | Communication Discipline | One question at a time, direct and concise |
| 13 | Model Selection | Match model size to task complexity |
| 14 | Hardware Constraints | Know what you can run where |
| 15 | Verification Handoff | Generate freely, hand off to specialists |
| 16 | Escalation Patterns | Know when to escalate vs handle yourself |
| 17 | Skill Authoring | Package repeat workflows |
| 18 | The Generic Workflow | 10 steps to build from zero |

## The Model Pipeline

```
Penny (fast extraction) → Morpheus (deep analysis) → Shakespeare (content writing)
```

| Model | Hardware | When |
|-------|----------|------|
| Penny | RTX 3060 12GB | Fast extraction, 32K ctx |
| Morpheus | RX 780M 16GB | Deep analysis, 32K ctx |
| Shakespeare | x86 server, 50GB RAM | Content writing, 24K ctx |

## QLoRA Adapter Quick Reference

| Adapter | Rank | Use Case |
|---------|------|----------|
| Intelligence | 64 | Deep discovery |
| Market | 64 | Pricing intelligence |
| Enrich | 32 | Data normalization |
| SEO | 32 | Keyword extraction |
| Competitor | 32 | Comparison analysis |
| Geo | 16 | Geographic pricing |

## Pre-Flight Checklist

1. Check Brian's schedule
2. Read other agents' dreams (last 24h)
3. Check knowledge bridge (pending messages)
4. Check question engine (unanswered)
5. Read SOUL.md and USER.md
6. Read memory/YYYY-MM-DD.md
7. If main session, read MEMORY.md
8. Check ~/.a2a-alert

## Escalation Levels

1. Self-repair (fix yourself, verify)
2. Knowledge bridge (ask another agent)
3. Question engine (ask Brian directly)
4. Telegram (urgent matters)

## Generic Workflow (10 Steps)

1. Define the goal
2. Identify the inputs
3. Identify the outputs
4. Design the pipeline
5. Choose the tools
6. Build the first version
7. Verify the output
8. Iterate
9. Package as a skill
10. Document the architecture

## Two-Phase Pattern (Section 15)

Generate freely (fast model) → Hand off to specialist (Morpheus/Shakespeare) → Verify → Refine → Final output

---

*Full training: `skill_view(name='vp-generic-strategies')`*