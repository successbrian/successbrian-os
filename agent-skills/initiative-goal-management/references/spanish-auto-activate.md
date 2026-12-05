# Learn Spanish (Auto-Activate After Tagalog Fluency)

**Goal ID:** 149 (`learn-spanish-auto`)
**Initiative:** 15 (Architecture Flip - Initiative & Graph Integration)
**Category:** skill_learning
**Status:** paused
**Time/week:** 0 hrs (until auto-activated)

## Auto-Activation Trigger

**Condition:** Tagalog goal (id=148) reaches Module 6 milestone: "Weekly Tagalog conversation habit"

**Monitoring:** Altair checks Tagalog progress each session startup via:
```sql
SELECT learning_resources, milestones FROM public.brian_goals WHERE id = 148;
```

When Module 6 milestone is marked complete, Altair executes:
```sql
UPDATE public.brian_goals 
SET status = 'active', time_investment_hours_per_week = 2.0
WHERE id = 149;
```

## 6 Modules (Mirror Tagalog Structure)

| Module | Focus | Trigger |
|--------|-------|---------|
| 1 | Basics: Greetings, Pronunciation, Core Vocabulary | Tagalog Module 6 complete |
| 2 | Daily Life Vocabulary | Tagalog Module 6 complete |
| 3 | Conversational Patterns | Tagalog Module 6 complete |
| 4 | Listening & Speaking | Tagalog Module 6 complete |
| 5 | Cultural Context | Tagalog Module 6 complete |
| 6 | Ongoing Practice | Tagalog Module 6 complete |

## Milestones

| Module | Deliverable |
|--------|-------------|
| 1 | 50 core words + basic greetings |
| 2 | Daily vocab + basic phrases |
| 3 | Hold 2-min basic conversation |
| 4 | Understand slow Spanish audio |
| 5 | Explain 3 cultural concepts |
| 6 | Weekly Spanish conversation habit |

## Tracking

Goal stored in `public.brian_goals` with:
- `status = 'paused'`, `time_investment_hours_per_week = 0`
- `notes`: "AUTO-ACTIVATE by Altair when Tagalog goal (id=148) reaches Module 6 milestone: 'Weekly Tagalog conversation habit'. Altair checks each session startup. No manual action needed."
- `learning_resources` JSONB: 6 modules with trigger conditions
- `milestones` JSONB: 6 module-based deliverables