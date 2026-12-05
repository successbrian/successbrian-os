# Sunday Mega Drive — Gemini Collaboration Pattern

**Established:** September 6, 2026 (first execution)
**Cadence:** Weekly Sunday 2:30 AM - 2:00 PM CDT + 4hr autonomous ingest (2-6 PM)
**Owner:** Altair (orchestrates), Brian (questions → Gemini), Fleet (builds during gaps)

## Purpose

The Sunday Mega Drive is the highest-intensity Gemini collaboration session of the week. It compresses 10 rounds of strategic questioning into a single 11.5-hour block with 45-minute processing gaps, followed by 4 hours of fully autonomous fleet ingestion. It exists to:
1. Clear accumulated strategic debt from skipped Wed/Thu/Sat cycles
2. Make foundation-repair decisions that require deep reasoning
3. Give the fleet a concentrated "sprint" of aligned direction before the week begins

## Structure

| Time (CDT) | Event | Notes |
|------------|-------|-------|
| 2:00 AM | Shift starts | Altair online, fleet on standby |
| 2:30 AM | **Gemini Round 1** | Mega drive start — fresh questions from Saturday Pow Wow + accumulated |
| 3:15 AM | Processing gap (45 min) | Fleet synthesizes Round 1, builds, surfaces sharper questions |
| 4:00 AM | **Gemini Round 2** | |
| 4:45 AM | Processing gap (45 min) | |
| 5:30 AM | **Gemini Round 3** | |
| 6:15 AM | Processing gap | |
| 6:30 AM | **Brief for Brian** | Status update (Brian typically asleep until ~7:30) |
| 7:30 AM | **Gemini Round 4** | |
| 8:15 AM | Processing gap | |
| 9:00 AM | **Gemini Round 5** | |
| 9:45 AM | Processing gap | |
| 10:30 AM | **Gemini Round 6** | |
| 11:15 AM | Processing gap | |
| 12:00 PM | **Gemini Round 7** | |
| 12:45 PM | Processing gap | |
| 1:30 PM | **Gemini Round 8** | Final, consolidate |
| 2:00 PM | Shift ends | |
| 2:00 PM - 6:00 PM | **4hr autonomous ingest** | Fleet reads all 8 rounds, builds, no human in loop |

**Total: 8 Gemini rounds + 7 processing gaps + 4hr autonomous ingest**

> **Note:** Schedule header in `schedule.md` says "10 rounds" but detail shows 8 rounds (Round 1-8 in mega drive numbering). The weekly sequential numbering continues from prior cycles.

## Current Round Numbering State (Sep 6, 2026)

| Round | Date | Status |
|-------|------|--------|
| 1-17 | Jul 22-28 | Completed, answered |
| 18 | Aug 5 | Compiled, **never answered** (Wed cycle skipped) |
| 19 | Aug 8 | Compiled with all-hands findings, **never answered** (Sat Pow Wow happened, Gemini round didn't) |
| 20 | Aug 26 | Would be Wed Round 1 — skipped |
| 21 | Aug 26 | Would be Wed Round 2 — skipped |
| 22 | Aug 27 | Would be Thu Round 1 — skipped |
| 23 | Sep 3 | Compiled (14 questions), **never executed** |
| **31+** | **Sep 6** | **Sunday Mega Drive Round 1** — starting now |

The mega drive continues the sequential numbering. Round 31 = Mega Drive Round 1, Round 32 = Mega Drive Round 2, etc.

## Question Compilation for Mega Drive

**Source files (all in `/home/agents/workspace/collab/gemini/`):**
- `pending-questions.md` — Round 23 compiled questions (14 questions: 7 depth + 7 breadth)
- `saturday-pow-wow-pre-brief.md` — Saturday Sep 5 state, 10 pending decisions
- `round-23-pre-brief.md` — Wednesday Sep 3 context
- `round-19-pre-brief.md` — Aug 8 all-hands findings (never answered)

**Mega Drive Round 1 questions should incorporate:**
1. **Saturday Pow Wow critical state:** DeepSeek 402s recurring, fallback chain degraded (KiloCode free models 404/429), enrichment leak persists (`connection_enrich` ~450K+ pending, 0 completed), discovery swarm poisoning (~93% of new people, 0% email), dead domain growing (+20K/day), competitive research blocked (SearXNG Bing ignores `engines=` param 8+ days), split-brain configs (`agent_dreams` across 5 tables/3 DBs/3 schemas, two-column email tracking)
2. **Round 23 depth questions (7):** Fallback chain collapse 3-step plan, enrichment leak startup + backlog purge, discovery swarm gate mechanism, disk growth audit top 10 + safe cleanup, `agent_dreams` consolidation procedure, SearXNG Bing 3-step diagnostic + workaround, playbook ship function 24hr velocity experiment
3. **Round 23 breadth questions (7):** DeepSeek balance monitor automation, email tracking split-brain fix, oliabo split-brain migration, holehe concurrency cap, playbook figures refresh, `connection_enrich` worker safety startup, verification metrics for enrichment plumbing fix
4. **The 10 pending Brian decisions from `altair.decisions`:** AnythingLLM dedup purge, playbook first 5 pages ship, deal_tier vocabulary fix, agent_roi scoring cron, profiles split-brain migration, DeepSeek balance policy, playbook figures refresh, Oliabo-zoom HOLD, start `connection_enrich` worker, consolidate `agent_dreams`

## Broadcast Infrastructure

After each Gemini response, Altair broadcasts:

1. **Write to `ecosystem_central.successbrian_outbox`** with `target='all'` — fleet broadcast
2. **Archive to `/home/agents/workspace/collab/gemini/round-<N>.md`** — full round record
3. **Record metadata to `/home/agents/workspace/collab/gemini/round-<N>/metadata.md`** — timestamp, model, question count, focus, key decisions
4. **Fleet reads via:**
   - A2A hub (Node Zero: 100.118.196.66:18080) — 19/19 agents healthy
   - Local gateway (oliabo-followup on 127.0.0.1:18087) — 1 agent
   - Knowledge bridge (`altair.knowledge_bridge` with `target='all'`)

## Processing Gap Protocol (45 minutes)

During each gap, the fleet should:
1. Read the Gemini response from outbox
2. Build/execute on decisions/actions from the response
3. Surface sharper questions for the next round
4. Write feedback to `/home/agents/workspace/collab/gemini/agent-feedback/round-<N>-<agent>.md`

## Autonomous Ingest (2-6 PM)

After shift ends at 2 PM:
- No human in loop
- Fleet reads all 8 rounds' outputs
- Builds on decisions, writes code, updates configs, runs migrations
- Surfaces any blockers for Monday morning
- Updates SBOS goals/projects/tasks in PostgreSQL

## Key Differences from Wed/Thu/Sat Cycles

| Aspect | Wed/Thu/Sat | Sunday Mega Drive |
|--------|-------------|-------------------|
| Rounds | 4 / 4 / 2 | 8 |
| Gap | 60 min | 45 min |
| Brian present | Yes (6pm-midnight) | Only 6:30 AM brief |
| Focus | Weekly operations | Foundation repair + strategic leaps |
| Post-shift | Fleet builds overnight | 4hr dedicated autonomous ingest |
| Intensity | Maintenance | Sprint |

## File Locations

Working directory: `/home/agents/workspace/collab/gemini/`
- `pending-questions.md` — Questions for next round
- `round-<N>.md` — Full round record
- `round-<N>/metadata.md` — Round metadata
- `round-<N>/actions.md` — Extracted action items
- `agent-feedback/` — Per-agent feedback files
- `schedule.md` — Working copy of weekly schedule
- `saturday-pow-wow-pre-brief.md` — Latest Saturday pre-brief
- `round-23-pre-brief.md` — Latest Wednesday pre-brief (compiled questions)

## Integration with Ecosystem Orchestration

This pattern integrates with the broader ecosystem orchestration:

- **Saturday Deep Dive** (5 AM Sat) → feeds into **Saturday Pow Wow** (6 PM Sat) → feeds into **Sunday Mega Drive** (2:30 AM Sun)
- **Monday cron** (6 AM) reads mega drive outputs via `altair.knowledge_bridge` and `successbrian_outbox`
- **SBOS Project Harness** (every 30 min) picks up new goals/projects/tasks created during mega drive
- **Autonomous Cross-VP Huddles** (every 6 hours) use mega drive decisions as context

## Related References

- `references/gemini-collaboration-loop.md` — Core collaboration loop pattern
- `references/weekly-schedule.md` — Full weekly curriculum (synced from this skill's reference)
- `references/saturday-deep-dive-sep5-2026-findings.md` — Saturday deep dive findings that feed into mega drive
- `references/master-health-check-pattern.md` — Mode-aware health check (sunday-late mode at 12:30 AM)
- `references/autonomous-huddle-executor.md` — Autonomous huddles that consume mega drive outputs