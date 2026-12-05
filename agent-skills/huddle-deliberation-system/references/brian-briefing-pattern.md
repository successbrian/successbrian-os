# Brian Briefing Pattern — One Question at a Time

**Established:** Aug 8, 2026
**Trigger:** Any huddle or powwow produces a decision that only Brian can make.

## Core Rules

1. **ONE question at a time.** Never present multiple questions in a single message. Brian processes one thing, answers, then move to the next.
2. **No walls of text.** The question should be self-contained in 2-4 sentences with essential context only. If Brian needs more detail, he'll ask.
3. **Never kill ideas — investigate why.** If Brian seems to reject something, ask "why" before moving on. He may have context you don't.
4. **Use `altair.brian_decisions` table** as the queue and audit trail. Every question gets a row with `decision_id`, `issue_id`, `question`, `context`, `asked_at`. Fill `answer` and `answered_at` when Brian responds.
5. **Question format:** State the situation (1 sentence), the stakes (1 sentence), the options if there are clear ones (1 sentence), then ask. Never longer than 4 sentences total.
6. **Don't re-ask answered questions.** Check `altair.brian_decisions` before asking. If `answered_at IS NOT NULL`, the question was resolved.

## Queue Management

```
-- Ask a new question
INSERT INTO altair.brian_decisions (decision_id, issue_id, question, context)
VALUES ('Q-001', 'I-003', 'Should DealsDesk be frozen?', 'Lost -$125 on last 2 flips...');

-- Record answer
UPDATE altair.brian_decisions 
SET answer = 'yes, freeze it', answered_at = NOW()
WHERE decision_id = 'Q-001';

-- Check unresolved
SELECT decision_id, question FROM altair.brian_decisions 
WHERE answered_at IS NULL ORDER BY asked_at;
```

## Common Pitfalls

- **Asking a question Brian already answered implicitly.** If Brian said "do X" and you come back with "should we do X?", you weren't listening.
- **Burying the question in a status update.** The question should be the FIRST thing Brian sees, not buried in paragraph 3.
- **Presenting a false choice.** Don't frame as "A or B?" when there are other options. If limited to 2, say why the others were ruled out.
- **Using jargon.** Define every acronym the first time. Brian doesn't live in the codebase.

## Example (Bad)

"Brian, based on our analysis of the DealsDesk pipeline velocity metrics from the Jul 6 week showing -$125 total_profit_usd with 2 deals_flipped and 7 deals_entered, combined with the Monetization Specialist's recommendation to freeze acquisitions and the fact that DIDS was never wired to deal_pipeline which has 7,014 deals at DISCOVERED status with dids_score=0.00, should we consider potentially freezing DealsDesk acquisitions until such time as the Buy Score formula can be validated as producing profitable pricing recommendations?"

## Example (Good)

"DealsDesk hasn't made any real money yet — 7,014 deals are sitting ungraded. Should we freeze acquisitions until the Buy Score proves it can price profitably?"
