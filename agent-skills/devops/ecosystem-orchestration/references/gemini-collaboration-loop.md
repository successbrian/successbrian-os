# Gemini Collaboration Loop

The structured weekly loop where Brian asks Gemini questions about the ecosystem, Altair broadcasts to the fleet, and agents build what was decided.

## The Full Skill

See the `ask-gemini-ecosystem-collab` skill for:
- Complete 8-step loop (compile → paste → respond → broadcast → feedback → consolidate → go/no-go → repeat)
- Agent responsibilities in the loop
- Round archive structure
- File locations

## Weekly Schedule (Gemini-Optimized)

**18 rounds + Pow Wow per week** (down from 28, per Gemini Round 5).

| Day | Rounds | Structure |
|-----|--------|-----------|
| Wednesday | 4 | 6pm, 8pm, 10pm, midnight with building gaps |
| Thursday | 4 | 6pm, 8pm, 10pm, midnight with building gaps |
| Saturday | 2 + Pow Wow | Altair pre-briefs week, Brian reviews, Gemini rounds follow |
| Sunday | 8 with 45min gaps | 2:30am start, processing gaps between rounds, 4hr autonomous ingest at 2pm |

**Full schedule:** `/home/agents/workspace/collab/gemini/schedule.md`

**Sunday Mega Drive Detail:** See `references/sunday-mega-drive-pattern.md` for complete pattern including round numbering state, question compilation sources, broadcast infrastructure, processing gap protocol, autonomous ingest, and integration with ecosystem orchestration.

## Reminder Crons

- 5:30pm Wed/Thu/Sat — regular session reminder
- 2:30am Sunday — mega drive reminder
- Wednesday 6am — mid-week micro-ingest (1hr automated sync)

## Archive

All rounds at `/home/agents/workspace/collab/gemini/round-<N>.md`.
Founding session (Jul 22-23): 5 rounds, 23 questions.