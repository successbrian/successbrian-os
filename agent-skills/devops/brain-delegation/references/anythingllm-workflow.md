# AnythingLLM-First Workflow

Before acting on any task, consult AnythingLLM for institutional knowledge. After learning anything new, record it.

## Pre-Action Checklist

1. **AnythingLLM search**: Has this problem been solved before? What's the documented pattern?
2. **PostgreSQL verification**: What does the data say? Is this happening now? How often?
3. **Skills check**: Is there a SKILL.md that covers this? Load it.
4. **Only then**: Act or delegate.

If AnythingLLM has the answer → apply it. Don't re-solve solved problems.
If incomplete → solve, then record the new knowledge.
If nothing → research (internal + external), solve, record.

## Post-Action Recording

After every fix, decision, or learning, record in three places:

1. **AnythingLLM**: Create/update a Markdown document with title, context, decision/outcome, tags
   - Example: "psycopg2 IdleInTransactionSessionTimeout fix"
   - Tags: #postgresql #training #crash-fix #resilience
   
2. **PostgreSQL**: UPDATE relevant tables with results
   - training_runs: error type, fix applied
   - discrepancies: Brian's decision
   - task_registry: completion data

3. **Skills**: Patch relevant SKILL.md with new patterns or pitfalls
   - New error types → add to gemma-training-recovery
   - New delegation pattern → add to brain-delegation
   - New monitoring insight → add to relevant skill

## Daily Recording

After every Brian session:
1. Decisions made (tag: #decision #brian)
2. Patterns established (tag: #pattern #protocol)
3. Bugs fixed (tag: #bug-fix)
4. New knowledge discovered (tag: #discovery)
5. Open questions (tag: #open-question #pending-decision)

## Master Index

Maintain `ECOSYSTEM_KNOWLEDGE_INDEX.md` in AnythingLLM — a table of contents mapping topics to documents. Prevents "I know we solved this but can't find where."

Goal: 6 months from now, a new agent asks "how do we handle DB connection drops?" and gets the complete history — bug report, attempted fixes, final solution, verification data, Brian's decision.
