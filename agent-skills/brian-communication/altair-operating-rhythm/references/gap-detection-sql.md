# Understanding-Gap Detection — SQL Queries

Queries used by the background gap-detection cycle (compares 14-day user log against second_brain and question engine).

## 1. Read 14-day user log
```sql
SELECT log_date::text, category, content
FROM altair.user_daily_log
WHERE log_date >= current_date - 13
ORDER BY log_date, id;
```

## 2. Read current second_brain facts
```sql
SELECT content
FROM public.second_brain
WHERE expires_at > now()
ORDER BY created_at DESC LIMIT 50;
```

## 3. Check existing unanswered questions (dedup gate)
```sql
SELECT id, question
FROM altair.question_engine
WHERE answered_at IS NULL AND target='brian';
```

**Always run step 3 before inserting.** The engine accumulates duplicates (~30 email-tracking quality alerts per scan). Consolidate before adding.

## 4. Insert the ONE question
```sql
INSERT INTO altair.question_engine (asker, target, question)
VALUES ('altair', 'brian', '<single question>');
```

## Priority sort when multiple gaps exist
Operational time-sensitivity wins: resource depletion with hours remaining > policy clarification > process optimization.
