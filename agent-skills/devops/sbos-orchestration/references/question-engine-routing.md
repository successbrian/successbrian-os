# Question Engine Routing — Aug 30 2026 Fix

## The Problem

SBOS has two question tables that do NOT talk to each other:

| Table | Rows | Owner | Used By |
|-------|------|-------|---------|
| `altair.question_engine` | ~500 | postgres | Question submitted by agents/systems, target='brian' or 'gemini' |
| `public.questions` | ~21 | postgres | question_loop.py routing script (every 15min) |

`question_loop.py` reads `public.questions`. It was never updated to read `altair.question_engine`. Result: 400+ questions sat unanswered for 30 days because they were in the wrong table.

## The Fix

Move unanswered questions from `altair.question_engine` to `public.questions` so the routing loop can process them:

```sql
-- Move unanswered questions older than 1 day to public.questions
INSERT INTO public.questions (question_text, source_agent, source_type, status, priority, context, created_at)
SELECT 
  LEFT(q.question, 500) as question_text,
  COALESCE(q.asker, 'unknown') as source_agent,
  COALESCE(q.target, 'ecosystem') as source_type,
  'open' as status,
  50 as priority,
  jsonb_build_object('original_id', q.id, 'original_table', 'question_engine') as context,
  q.created_at
FROM altair.question_engine q
WHERE q.answered_at IS NULL
  AND q.created_at < NOW() - INTERVAL '1 day';

-- Mark moved questions as processed
UPDATE altair.question_engine qe
SET answered_at = NOW(),
    answer = 'Routed to public.questions for question_loop processing'
WHERE qe.answered_at IS NULL
  AND qe.created_at < NOW() - INTERVAL '1 day';
```

## Routing Logic (question_loop.py)

`question_loop.py` reads `public.questions` every 15min and routes by:

```
if explicit routed_to exists → use it
elif source_type = 'brian' → brian (spawn task in public.tasks)
elif source_type = 'gemini' → gemini (push to knowledge_bridge)
elif confidence < 0.40 → gemini
elif confidence < 0.70 → self_research (spawn deep_research_ideas row)
elif confidence >= 0.70 → archive (mark answered)
else → self_research (confidence was NULL → default)
```

Key insight: NULL confidence → default `self_research` (goes to `public.deep_research_ideas`). Questions with confidence=0.35 go to gemini.

## Brian's Routing Preference

1. **Deep/mini research systems** → process throughout the day
2. **Very hard questions** → Brian copies to Gemini Pro manually
3. **Systemic questions** → SBOS processes automatically

## Verifying the Loop

```bash
# Run the loop manually
cd /home/successbrian/.hermes/scripts && python3 question_loop.py

# Check question counts
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -t -c "
SELECT 'public.questions' as tbl, COUNT(*) FROM public.questions WHERE status='open'
UNION ALL
SELECT 'altair.question_engine', COUNT(*) FROM altair.question_engine WHERE answered_at IS NULL;
"
```

## Schema Comparison

`altair.question_engine`: id, asker, target, question, answered_at, answer, created_at
`public.questions`: id, question_text, source_agent, source_type, confidence_signal, routed_to, status, answer_text, priority, context, created_at, ...

The schemas are different — cannot join directly. Use context JSONB field to track original question_engine ID.

## Lesson

When building routing systems: the producer (question_engine writer) and consumer (question_loop.py) must use the SAME table. A third table that nobody routes from is a black hole. Fixed by bridging the two tables with a one-time migration, not by rewriting the routing script.
