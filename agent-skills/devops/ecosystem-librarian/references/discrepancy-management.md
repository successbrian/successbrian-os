# Discrepancy Management Protocol

When two trusted sources give conflicting guidance on the same decision.

## The Freeze-and-Consult Pattern

```
Source A (e.g., Gemini Pro): "Do X"
Source B (e.g., Brian Lathe): "Do Y"
    ↓
FREEZE — Task stays in current state. Nothing changes.
    ↓
RECORD — INSERT into altair.discrepancies. Status: unreviewed.
    ↓
CONTINUE — Work on everything else. This task stays frozen.
    ↓
SURFACE — At next Brian interaction, present the discrepancy.
    ↓
WAIT — No guessing. No inferring. No "Brian would probably..."
    ↓
BRIAN DECIDES → Unblock task, apply decision, UPDATE record.
```

## The Brain Doesn't Pick a Winner

- If Altair picks Brian over Gemini: might miss a genuinely better approach Brian would have approved if asked
- If Altair picks Gemini over Brian: overriding a standing order from the person who built the system
- If Altair picks neither and guesses: making up solutions without authority
- **Only correct answer: FREEZE, RECORD, ASK.**

## Time Limits

- Task stays frozen until Brian explicitly unblocks
- If discrepancy is critical and time-sensitive: take DEFENSIVE action (backup, pause workers) but NOT offensive action (don't rewrite code)
- Most discrepancies can wait 8+ hours for Brian

## Database

Table: `llm_trainer.altair.discrepancies`

```sql
id SERIAL PRIMARY KEY,
created_at TIMESTAMPTZ DEFAULT NOW(),
reviewed_at TIMESTAMPTZ,
topic TEXT NOT NULL,
source_a TEXT NOT NULL,       -- e.g., 'Gemini Pro', 'DeepSeek API'
position_a TEXT NOT NULL,      -- what source A says
source_b TEXT NOT NULL,        -- e.g., 'Brian Lathe', 'actual behavior'
position_b TEXT NOT NULL,      -- what source B says
context TEXT,
my_assessment TEXT,            -- Altair's analysis
brian_decision TEXT,           -- Brian's decision (filled in after review)
status TEXT DEFAULT 'unreviewed',
severity TEXT DEFAULT 'note',  -- critical, important, note
tags TEXT[]
```

## What Counts as a Discrepancy

**YES (record these):**
- Two trusted sources give conflicting guidance on the SAME decision
- Documentation says X, reality shows Y
- External AI suggests Z, Brian's standing order says W

**NO (don't record these):**
- Different perspectives on unrelated things
- Preferences (tabs vs spaces)
- Different strengths (Gemini is good at architecture, DeepSeek at code)

## Auto-Resolution Rules

During Crew 2, the librarian can auto-resolve note-level discrepancies that match Brian's known standing orders:
- "Use cloud storage" → standing order: no cloud, K11 only → auto-resolve
- "Buy a GPU" → standing order: CPU-only → auto-resolve
- "Pay for API" → standing order: free tiers preferred → auto-resolve

Auto-resolved items get `status='resolved'` with `brian_decision='Auto-resolved: contradicts standing policy'`.
