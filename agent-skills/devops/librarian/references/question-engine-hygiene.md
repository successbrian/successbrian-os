
# Question Engine Hygiene

## The Duplication Crisis (Nov 1 2026)

The `altair.question_engine` table accumulated 212 unanswered questions for target 'brian'. Nearly all are duplicates of 4-5 core topics asked repeatedly over 40+ days with zero responses:

| Topic | Approx. Copies | Days Unanswered |
|-------|---------------|-----------------|
| Qwen3.6 35B-A3B routing (SOUL.md default) | 30+ | 40+ |
| Content360 build vs buy (Oct 19 contradiction) | 30+ | 12+ |
| Crew2 blast in-blast execution scope | 20+ | 36+ |
| user_daily_log emptiness (tool input) | 10+ | 40+ |
| Question engine backlog purge approach | 10+ | 5+ |

**Pattern:** Each question gets asked 10-30 times across sessions without Brian responding. The tool has no dedup or suppression mechanism.

## Prevention Rule

Before inserting any question:
1. Check for existing unanswered questions on the same topic
2. If the question has been asked 3+ times with zero responses, STOP and surface the backlog as a single meta-question: "You have N unanswered questions on X topics — should I purge duplicates and present ONE per cycle, or do you want a different approach?"
3. Never ask the same substantive question twice — if Brian doesn't answer the first time, don't keep asking it in subsequent sessions

## Purge Pattern

When the backlog exceeds ~50 entries and duplicates represent >80% of entries:
1. Group unanswered questions by topic (extract the core question from each)
2. Present ONE summary meta-question per topic
3. Ask the user which topics deserve to remain unanswered (they may have already answered and just not told you)
4. After user confirms purge approach, delete duplicates: `DELETE FROM altair.question_engine WHERE id IN (<duplicates>)`
