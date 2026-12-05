# Weekly Gemini Collab Schedule

**Established:** July 23, 2026
**Optimized by:** Gemini Pro (Round 5) — reduced from 28 to 18 rounds to prevent burnout
**Cadence rule:** Every session starts with reading the previous round's findings, then Brian types questions to Gemini.

## Wednesday (Idemia 5:30pm-2am) — 4 rounds with building gaps

| Time | Event |
|------|-------|
| 6:00 PM | Gemini Round 1 — fresh questions from the week's work |
| 7:00 PM | System builds, fleet processes |
| 8:00 PM | Gemini Round 2 |
| 9:00 PM | System builds, fleet processes |
| 10:00 PM | Gemini Round 3 |
| 11:00 PM | System builds, fleet processes |
| 12:00 AM | Gemini Round 4 — final, consolidate |
| 1:00 AM | Fleet builds on everything learned |

## Thursday (Idemia 5:30pm-2am) — 4 rounds with building gaps

| Time | Event |
|------|-------|
| 6:00 PM | Gemini Round 5 |
| 7:00 PM | System builds, fleet processes |
| 8:00 PM | Gemini Round 6 |
| 9:00 PM | System builds, fleet processes |
| 10:00 PM | Gemini Round 7 |
| 11:00 PM | System builds, fleet processes |
| 12:00 AM | Gemini Round 8 — final, consolidate |
| 1:00 AM | Fleet builds on everything learned |

## Saturday (Idemia 5:30pm-2am) — 2 rounds + Pow Wow

| Time | Event |
|------|-------|
| 5:30 PM | Altair compiles weekly report (automated pre-brief) |
| 6:00 PM | **Pow Wow** — Brian reviews the week with all agents |
| 7:00 PM | Gemini Round 9 — strategic questions from the Pow Wow |
| 8:00 PM | System builds, fleet processes |
| 9:00 PM | Gemini Round 10 |
| 10:00 PM | Fleet builds, prepares for Sunday mega drive |

## Sunday (Idemia 2am-2:30pm) — 10 rounds with 45-minute processing gaps

| Time | Event |
|------|-------|
| 2:00 AM | Shift starts |
| 2:30 AM | Gemini Round 11 — mega drive start |
| 3:15 AM | Processing gap (45min — system synthesizes) |
| 4:00 AM | Gemini Round 12 |
| 4:45 AM | Processing gap |
| 5:30 AM | Gemini Round 13 |
| 6:15 AM | Processing gap |
| 6:30 AM | Brief for Brian |
| 7:30 AM | Gemini Round 14 |
| 8:15 AM | Processing gap |
| 9:00 AM | Gemini Round 15 |
| 9:45 AM | Processing gap |
| 10:30 AM | Gemini Round 16 |
| 11:15 AM | Processing gap |
| 12:00 PM | Gemini Round 17 |
| 12:45 PM | Processing gap |
| 1:30 PM | Gemini Round 18 — final, consolidate |
| 2:00 PM | Shift ends |
| 2:00 PM - 6:00 PM | 4hr autonomous ingest — fleet reads, learns, builds |

**Weekly total: 18 rounds + building gaps + Saturday Pow Wow.**

## The Pattern

1. Brian types questions → Gemini
2. Gemini answers
3. Brian pastes Gemini response → Altair
4. Altair broadcasts fleet → outbox
5. Fleet reads, thinks, builds during the gaps
6. Next round Brian has fresher questions because the fleet was building

The processing gaps between rounds are essential — they let the fleet read what Gemini said, build what was decided, and surface new questions for the next round. Without them, the loop becomes churn.

## Key Rule

- **Wednesday/Thursday:** 4 rounds each, building gaps between
- **Saturday:** Altair pre-briefs the week, then Pow Wow, then 2 rounds
- **Sunday:** Mega drive — 10 rounds with 45-minute gaps, then 4 hours of autonomous fleet ingest
- **Crew 2 (8am-4:30pm):** No Gemini rounds. Fleet runs autonomously.
- **Sleep (~2:15am-7:30am):** Fleet runs autonomously.
- **Idemia (5:30pm-2am):** Chat is open — Gemini rounds happen here.
