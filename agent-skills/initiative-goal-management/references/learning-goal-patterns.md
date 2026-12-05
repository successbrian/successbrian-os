# Learning Goal Patterns — SBOS (Sep 2026)

This document captures the **class-level patterns** for creating and managing personal/learning goals in `public.brian_goals` — the patterns used for Brian's skill_learning goals (ecosystem architect training, Tagalog/Spanish/French quadrilingual pipeline, guitar, public speaking, AI presence).

---

## Pattern 1: Self-Paced, No Fixed Deadline

**When to use:** Goals where progress depends on available time, not calendar dates. No external deadline exists.

**Implementation:**
- `time_investment_hours_per_week` = realistic available hours (e.g., 2.0)
- `target_date` = omit or set far future
- `notes` = "Self-paced, no fixed deadline. ~X hrs/week when available."
- `milestones` = module-based (deliverable-based), NOT week-based

**Example:** Ecosystem Architect Training (id=147)
- 12 modules, each with hands-on exercises
- Milestones: "SSH to any node", "List n8n workflows", "Explain task flow", etc.
- No target dates on milestones — just order

---

## Pattern 2: Auto-Activate on Trigger (Chained Goals)

**When to use:** Sequential skill dependencies where Goal B should start only after Goal A reaches a milestone.

**Implementation:**
- Goal A (active): `status = 'active'`, `time_investment_hours_per_week > 0`
- Goal B (paused): `status = 'paused'`, `time_investment_hours_per_week = 0`
- Goal B `notes` = "AUTO-ACTIVATE by Altair when Goal A reaches [specific milestone]"
- Altair monitors at session startup (checks `brian_goals` progress) and flips Goal B to `active` with hours allocation

**Example:** Language Pipeline
1. Tagalog (id=148) — active, 2 hrs/week
2. Spanish (id=149) — paused, 0 hrs/week, trigger: "Tagalog Module 6: Weekly Tagalog conversation habit"
3. French (id=150) — paused, 0 hrs/week, trigger: "Spanish Module 6: Weekly Spanish conversation habit"

**Altair's monitoring query (session startup):**
```sql
SELECT g.id, g.goal_name, g.milestones, g.status, g.time_investment_hours_per_week
FROM public.brian_goals g
WHERE g.category = 'skill_learning' AND g.status IN ('active', 'paused')
ORDER BY g.id;
```

---

## Pattern 3: Module-Based Milestones (Not Week-Based)

**When to use:** Learning goals where progress is measured by competency, not calendar time.

**Structure in `milestones` JSONB:**
```json
[
  {"module": 1, "focus": "Basics: Breathing, Voice, Posture, Presence", "deadline": "2026-09-30", "deliverable": "30-sec intro without filler, steady voice"},
  {"module": 2, "focus": "Structure: Openings, Closings, Transitions, Storytelling", "deadline": "2026-10-15", "deliverable": "5-min structured talk with clear arc"},
  {"module": 3, "focus": "Delivery: Pacing, Emphasis, Eye Contact, Movement", "deadline": "2026-10-31", "deliverable": "10-min talk with varied pace/emphasis"}
]
```

**Key fields per milestone:**
- `module` — sequence number
- `focus` — what this module covers
- `deadline` — optional, only if external constraint exists
- `deliverable` — concrete observable outcome

**vs. Week-Based (avoid):**
```json
// ❌ Don't do this for self-paced learning
{"name": "Week 1: Basics", "target_date": "2026-09-15"}
{"name": "Week 2: Structure", "target_date": "2026-09-22"}
```

---

## Pattern 4: Learning Resources as Structured JSONB

**`learning_resources` field stores:**
```json
{
  "modules": [
    {"module": 1, "focus": "Linux + Tailscale + SSH", "hands_on": ["ssh to Alpha", "systemctl status", "journalctl -u"]},
    {"module": 2, "focus": "PostgreSQL + SBOS Schemas", "hands_on": ["psql query initiatives", "query graph_nodes"]}
  ],
  "target_songs": ["Calling On You - Stryper", "Beyond Belief - Petra"],
  "practice_schedule": "30 min, 3-4 days/week (realistic)",
  "song_breakdowns": ["/home/successbrian/song-callin-you-stryper.md", "/home/successbrian/song-beyond-belief-petra.md"]
}
```

**For speaking/technical goals:**
```json
{
  "modules": [
    {"module": 1, "focus": "Basics: Breathing, Voice, Posture, Presence", "deadline": "2026-09-30"},
    {"module": 2, "focus": "Structure: Openings, Closings, Transitions", "deadline": "2026-10-15"}
  ],
  "talk_structure": [
    {"section": "Intro", "time": "5 min"},
    {"section": "Demo", "time": "10 min"}
  ],
  "prep_timeline": {
    "2026-09": "Outline + core message",
    "2026-10": "Slide deck + demo script"
  },
  "core_message": "I built a live, revenue-generating agent ecosystem from scratch.",
  "speaking_circuit_goal": "After event: target 4+ speaking gigs/year"
}
```

---

## Pattern 5: Urgent/Deadline-Driven Goals

**When to use:** External deadline exists (conference, event, submission).

**Implementation:**
- `time_investment_hours_per_week` = aggressive (3-4 hrs)
- `notes` = "URGENT: [Event] = [Date]. THIS IS X MONTHS AWAY. [Specific deadline]."
- Milestones have `target_date` tied to external constraints
- Explicit "CHECK IMMEDIATELY" for proposal deadlines

**Example:** Console Room 2027 Speaking (id=151)
- Event: Jan 22-24, 2027 (~4.5 months)
- Speaker proposal deadline: unknown, may have passed
- `notes`: "URGENT: ... Speaker proposals may have already closed or closing soon - CHECK IMMEDIATELY."

---

## Pattern 5b: Compressed Timeline with Parallel Tracks

**When to use:** Multiple urgent goals feeding the SAME event, with different skill domains (e.g., speaking + content + guitar for different years).

**Implementation:**
- Each track gets its own goal row with hours allocation
- `notes` explicitly link them: "Feeds Console Room 2027 talk" / "Foundation for Console Room 2027 talk"
- Shared `initiative_id` links them in the graph
- Weekly time budget must be realistic: sum all tracks ≤ available hours

**Example:** Console Room 2027 (3 parallel tracks)
- Goal 151: Speak at Console Room 2027 (4 hrs/week) — the talk itself
- Goal 152: Learn Public Speaking (2.5 hrs/week) — foundation skill
- Goal 153: Build AI Public Presence (3 hrs/week) — content pipeline
- **Total: 9.5 hrs/week** — aggressive but deadline-driven

---

## Pattern 6: Separate but Linked Goals

**When to use:** Multiple goals targeting the same event but different activities.

**Implementation:**
- Each goal has its own `brian_goals` row
- `notes` explicitly state: "SEPARATE from [other goal]"
- Shared initiative_id links them in the graph
- Different `time_investment_hours_per_week` allocations

**Example:** Console Room 2027
- Goal 151: Speak at Console Room 2027 (4 hrs/week)
- Goal 152: Learn Public Speaking (2.5 hrs/week) — "SEPARATE from guitar performance (2028 DWCon)"
- Goal 1: Learn Guitar (3.5 hrs/week) — "TARGET EVENT: 2028 Doctor Who Convention"

---

## Pattern 7: Purchase-Dependent Goals

**When to use:** Goal requires a purchase (guitar, equipment, course) before meaningful progress can start.

**Implementation:**
- `time_investment_hours_per_week` = planned hours (not 0 — goal is active, just waiting on purchase)
- `notes` = "PURCHASE REQUIRED: [item] — [timing/condition]. Resume: [date/trigger]"
- `learning_resources` includes purchase spec/criteria
- Milestones include "Purchase [item]" as first deliverable

**Example:** Guitar (id=1)
- 3.5 hrs/week (active, not paused)
- Notes: "GUITAR PURCHASE: After Console Room 2027 (Jan 22-24, 2027)."
- First milestone: "Purchase electric guitar + amp"

---

## SQL Template for Learning Goal Creation

```sql
INSERT INTO public.brian_goals (
  goal_name, goal_slug, category, description, current_level, target_level,
  priority, status, initiative_id, time_investment_hours_per_week,
  learning_resources, milestones, notes, source
) VALUES (
  '<Goal Name>',
  '<goal-slug>',
  'skill_learning',
  '<description>',
  '<current_level>',   -- beginner, intermediate, advanced, expert
  '<target_level>',    -- beginner, intermediate, advanced, expert
  '<priority>',        -- low, medium, high, critical
  '<status>',          -- not_started, in_progress, paused, completed, maintained
  <initiative_id>,
  <hours_per_week>,    -- numeric, 0 for paused
  '<learning_resources_jsonb>',  -- structured per patterns above
  '<milestones_jsonb>',          -- structured per patterns above
  '<notes>',           -- include pattern type: self-paced, auto-activate, urgent, etc.
  'brian_manual'
) RETURNING id;
```

---

## Query: View All Learning Goals with Pattern Type

```sql
SELECT
  id,
  goal_name,
  category,
  current_level,
  target_level,
  status,
  time_investment_hours_per_week,
  initiative_id,
  CASE
    WHEN notes LIKE '%Self-paced%' THEN 'self-paced'
    WHEN notes LIKE '%AUTO-ACTIVATE%' THEN 'auto-activate'
    WHEN notes LIKE '%URGENT%' THEN 'urgent-deadline'
    WHEN notes LIKE '%SEPARATE from%' THEN 'separate-linked'
    WHEN notes LIKE '%PURCHASE REQUIRED%' THEN 'purchase-dependent'
    ELSE 'standard'
  END AS pattern_type,
  notes
FROM public.brian_goals
WHERE category = 'skill_learning'
ORDER BY id;
```

---

## Altair's Session-Startup Check for Auto-Activate Goals

```sql
-- Check paused goals whose triggers may have been met
SELECT g.id, g.goal_name, g.notes, g.status, g.time_investment_hours_per_week,
       g.milestones,
       -- Check if any completed milestone matches trigger
       (SELECT jsonb_array_elements(g.milestones)->>'completed' = 'true') AS has_completed
FROM public.brian_goals g
WHERE g.category = 'skill_learning'
  AND g.status = 'paused'
  AND g.notes LIKE '%AUTO-ACTIVATE%';
```

If trigger condition met: `UPDATE public.brian_goals SET status = 'active', time_investment_hours_per_week = <allocated_hours> WHERE id = <goal_id>;`

---

## Summary: Learning Goal Patterns Quick Reference

| Pattern | Status | Hours/Week | Milestones | Trigger |
|---------|--------|------------|------------|---------|
| Self-paced | active | >0 | Module-based, no dates | None |
| Auto-activate | paused → active | 0 → >0 | Module-based | Other goal's milestone |
| Urgent deadline | active | 3-4 | Date-based | External event |
| Separate-linked | active | varies | Per goal | Same initiative/event |
| Foundation skill | active | >0 | Module-based with deadlines | Feeds urgent goal |
| Purchase-dependent | active | >0 | Purchase first, then learning | Purchase completed |

---

*Added to initiative-goal-management skill references — Sep 14, 2026*
*Source: Session creating Brian's learning pipeline (ecosystem architect, quadrilingual, guitar, public speaking, AI presence)*
*Updated Sep 14, 2026: Added Pattern 7 (Purchase-Dependent Goals) from guitar goal requiring purchase after Console Room 2027*