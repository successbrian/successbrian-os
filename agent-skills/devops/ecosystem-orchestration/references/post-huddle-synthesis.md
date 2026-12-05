# Post-Huddle Synthesis & Brian Decision Queue

**Added:** Aug 8, 2026 — Altair
**Context:** After running 9 parallel one-on-one VP huddles, Brian asked to consolidate all findings, sort by priority, and present questions one at a time.

## When to Use

After any multi-huddle session (2+ VP one-on-ones, or after weekly-council powwow). The raw huddle outputs are valuable individually but MUST be synthesized into a unified action plan before presenting to Brian.

## The Synthesis Pipeline

```
[Huddle 1..N outputs] → [Extract key findings] → [Sort into priority tiers]
    ↓
[Identify Brian-blocked items] → [Build decision queue] → [Present ONE question]
    ↓
[Create master issue board] → [Wire into continuous loop]
```

## Priority Tiers

| Tier | Label | Criteria | Response Time |
|------|-------|----------|---------------|
| 🔥🔥🔥 | CRITICAL | Revenue-impacting + immediate action this weekend | <24 hours |
| ⚡ | HIGH | Infrastructure blocker or cascading failure | This week |
| ⚠️ | MEDIUM | Important but not blocking | Next 2 weeks |
| 📋 | AWARENESS | Planning, future decisions, FYI | When ready |

## Master Issue Board Format

Each issue gets: ID, Priority, Source Huddle, Problem (what), Fix (how), Owner (who), Brian Decision (if blocked).

File: `/home/successbrian/altair/system/MASTER-ISSUES.md`

## Brian Decision Queue

### The One-Question Rule

Brian said explicitly: "prepare questions with Brian as needed (questions asked one by one)." This is a hard rule — never present multiple questions at once. Each answer may change the priority or relevance of subsequent questions.

### Question Format

```
### Q-00N — Short Title
**Priority:** 🔥/⚡/⚠️/📋 | **Source:** [Huddle name]
**Context:** [One sentence of background]
**Question:** [Single binary or choice question]
```

### Queue Management

- Queue lives in `/home/successbrian/altair/decisions/BRIAN-DECISIONS.md`
- Two sections: QUEUED (ordered by priority) and ANSWERED (with Brian's response)
- When Brian answers, record it immediately, then present the NEXT question
- Deduplicate — many huddles may surface the same decision. Merge them into one question.
- After all questions answered, update MASTER-ISSUES.md to reflect resolved blockers

### Presentation Rule

Ask the question. Include ONLY the context needed to answer it. Don't narrate the whole huddle. Don't give walls of text. One question = one focused paragraph.

## The Three-Circle Architecture

The synthesis revealed a natural architecture for continuous ecosystem improvement:

```
Circle 1: HUDDLES (Altair ↔ VP)
  → Deep-dive domain issues → Action items → If blocked by Brian → Circle 3

Circle 2: POWWOWS (All VPs)
  → Cross-domain priorities → Voting → Resource allocation → If blocked → Circle 3

Circle 3: BRIAN BRIEFINGS (Altair ↔ Brian)
  → One question at a time → Decision recorded → Unblocks Circles 1 & 2
```

File: `/home/successbrian/altair/system/ARCHITECTURE.md`

## Standard Output Directory

Brian instructed: "put all files at /home/altair/ if a location hasn't been set yet."

The directory created: `/home/successbrian/altair/` (permission denied on /home/altair/)

```
/home/successbrian/altair/
├── system/
│   ├── ARCHITECTURE.md      — Three-circle system design
│   ├── MASTER-ISSUES.md     — Priority-sorted issue board
│   └── SCHEDULE.md          — Weekly huddle/powwow cadence
├── huddles/                 — One-on-one huddle reports
├── powwows/                 — Group powwow summaries
├── briefings/               — Brian briefing transcripts
├── decisions/
│   └── BRIAN-DECISIONS.md   — Question queue + answers
└── reports/                 — Ecosystem health snapshots
```

## Pitfalls

- **Don't present the raw huddle outputs to Brian.** Nine 400-second huddle reports is a firehose. Synthesize first.
- **Don't ask multiple questions at once.** Brian explicitly asked for one at a time. Respect it.
- **Don't merge unrelated decisions.** "Approve $5K DealsDesk budget" and "Kill 11-step content pipeline" are separate. Queue them separately.
- **Record answers immediately.** When Brian answers, update BRIAN-DECISIONS.md before the next question. Don't rely on memory.
- **Deduplicate across huddles.** Two VPs may surface the same Brian decision. Merge into one question. Note both sources.
