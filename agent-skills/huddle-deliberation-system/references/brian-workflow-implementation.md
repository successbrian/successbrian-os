# Brian-Requested Workflow Implementation Details

This document captures the specific workflow and implementation details requested by Brian during the huddle session on August 7, 2026.

## Brian's Exact Workflow Request

Brian specified that each huddle session should follow this precise flow:

1. **Brian provides initial prompt/context**
2. **Altair responds** (looking for weaknesses/opportunities as directed)
3. **VP agent reviews and responds**
4. **Altair digs deeper** with follow-up questions
5. **VP agent responds** to deeper inquiry
6. **Altair suggests potential agreements** on round 3
7. **VP agent agrees/disagrees/refines**
8. **System automatically tracks agreements/tasks** in database
9. **Session summarizes** and sets status to 'completed'
10. **Brian can inject next question/topic** to start new session

This is not a generic deliberation framework but a specific, repeatable process that Brian wants followed consistently.

## Implementation Details

### Rich Layout Split-Pane Implementation

The system implements a true split-pane interface using `rich.Layout`:

```
+---------------------------------------------------------------+
| Header: Session info, topic, round tracking                   |
+---------------------+-----------------------------------------+
| Left Pane (Green)   | Right Pane (Red)                      |
| Altair (VP Infra)   | Selected VP Agent                     |
|                     |                                       |
|                     |                                       |
+---------------------+-----------------------------------------+
| Bottom Pane (Yellow): Agreements & Tasks                      |
+---------------------------------------------------------------+
| Footer: Input area with command help                          |
+---------------------------------------------------------------+
```

Key implementation points:
- Uses `rich.Layout` NOT Textual (Textual's async model conflicts with blocking agent calls)
- Renders as static terminal output that scrolls naturally
- Model names shortened for display (e.g., `nemotron 120b`)
- All data persisted to database for querying and review

### VP Agent Picker Enhancements

The VP agent selection interface meets Brian's request for robustness:

**Selection Methods:**
1. **Numerical**: Type 1, 2, 3... to select from list
2. **Keyboard Navigation**: Use ↑������↓ arrows to navigate, Enter to confirm
3. **Name Matching**: Type agent name directly (case-insensitive)

**Features:**
- Clear visual indication of selected option
- Professional presentation with borders and styling
- Fallback to database-stored VP list (`huddle_vps` table)
- Default list includes: dealsdesk, enrichment-specialist, gotbackup, onetrade, real-estate-lead, monetization-specialist, vera, lyra, mavity

### Database Schema Implementation

The system uses the following tables in `ecosystem_central.public`:

| Table | Purpose |
|-------|---------|
| `huddle_sessions` | One row per huddle (id, left_agent, right_agent, status, topics_count, rounds_total, summary) |
| `huddle_messages` | Every agent message (session_id, topic, round_num, agent, content, response_time_ms) |
| `huddle_agreements` | Per-topic agreements from round 3 (topic, agreement, unresolved, agreed_by) |
| `huddle_tasks` | Extracted action items (agent, task, source_topic, status) |
| `huddle_reviews` | Post-huddle review by Meghan/Lyra/Mavity (reviewer, findings, changes_needed) |
| `huddle_notifications` | Agent notifications about decisions (agent, decision_summary, ack_at) |

**Status Flow**: `active` → `review_pending` → `reviewed` → `decisions_finalized`

### 3-Round Deliberation Protocol

Each topic follows exactly three rounds:

**Round 1 (Altair leads)**:
- State initial positions
- Identify surface-level agreements/disagreements
- Basic topic introduction and framing

**Round 2 (Deep dive)**:
- Challenge assumptions and disagreements
- Request clarification and additional data
- Refine positions based on new information
- Dig into underlying concerns and opportunities

**Round 3 (Finalization)**:
- Summarize AGREEMENT items
- Document UNRESOLVED issues
- Define ACTION items with clear owners
- Prepare for session completion and review

### Workflow Commands

The system implements specific commands to support the workflow:

- `/topic <name>` - Set discussion topic for current round
- `/agree <text>` - Log formal agreement (typically round 3)
- `/task <agent> <description>` - Assign action item to specific agent
- `/unresolved <text>` - Log outstanding issues needing follow-up
- `/round` - Advance to next deliberation round
- `/summary` - Show current session summary
- `/help` - Display command reference
- `/quit` - End session cleanly (triggers finalization)

### Reusability Features

Unlike a "one-and-done" chat, this system is designed for repeated use:

- Each session creates a new database record
- Previous context is automatically loaded at startup
- All sessions are queryable and reviewable
- No session state persists in memory between runs
- Each huddle is independent but contributes to organizational knowledge
- Meghan (CEO) reviews all sessions via knowledge bridge notifications

## Key Learnings from Implementation

1. **Parameterized Queries Are Essential**: When logging agent messages containing quotes, multi-line text, or user-generated content, ALWAYS use parameterized queries to avoid SQL syntax errors.

2. **Multi-line Content Handling**: The sqlite3 module handles newlines and quotes correctly when using parameterized queries.

3. **Timestamp Precision**: Using `datetime.datetime.now()` provides microsecond precision for ordering messages in rapid deliberation.

4. **Session Management**: Creating the session first, then logging messages and agreements ensures referential integrity.

5. **Rich Layout Over Textual**: Rich Layout provides better compatibility with blocking subprocess calls needed for agent interactions.

## Sample Session Flow

Following Brian's exact workflow:

```
> /topic Buy Score formula refinement

[Round 1]
Altair: I've noticed our current Buy Score formula has issues with volatile GPU pricing...
DealsDesk: You're right - I've been testing a weighted average approach favoring recent sales...

> /round  [Advance to round 2]

[Round 2]
Altair: Let's implement this as a 1-week A/B test: 7-day sales 50% weight, 8-14 days 30%, 15-30 days 20%...
DealsDesk: Agreed on the test parameters. I'll modify the scoring engine tonight.

> /round  [Advance to round 3]

[Round 3]
Altair: Let's formalize our agreement and assign tasks...
> /agree Implement weighted average Buy Score formula: recent sales (last 7 days) 50% weight, 8-14 days 30% weight, 15-30 days 20% weight. Test against current formula for 1 week.
> /task altair Verify the weighted average formula math and update grading engine
> /task dealsdesk Implement and test the new Buy Score formula in scanning pipeline

> /quit  [Session completes, summarizes, and sets status to completed]
```

## Integration Points

- **Meghan CEO Review**: Knowledge bridge notification after each huddle. Meghan queries `huddle_messages` and `huddle_agreements` during her daily cycle.
- **SBOS Integration**: After CEO review approves decisions, they're written to `sbos_log()`.
- **No Separate Review Cron**: Meghan handles review in her daily CEO cycle.

## Pitfalls to Avoid

- **Don't skip rounds**: Each topic must go through all three rounds for proper deliberation
- **Always use parameterized queries**: For any user-generated content going to database
- **Clear topic specification**: Use format `TOPIC: name — summary` for reliable extraction
- **Session finalization**: Always let the session complete to proper 'completed' status
- **Database connection handling**: Properly close connections to avoid locks