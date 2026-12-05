# One-on-One VP Huddle Output Format

Standard deliverable format for one-on-one VP huddles (Altair ↔ single VP). Used when running via delegate_task in batch parallel mode.

## Structure

1. **Header:** Date, time, type, mode. VP names and roles.
2. **Round 1 — Altair Opens: Proposed Agenda.** Altair presents 2-4 agenda items with data-backed context. Database queries included.
3. **Round 2 — VP Responds.** VP role-plays their persona (revenue-obsessed, strategic, etc.). Pushes back, refines, offers counter-proposals.
4. **Round 3 — Altair Responds.** Addresses VP's points. Identifies agreement and disagreement areas.
5. **Round 4 — VP Final Position.** Closes with consensus items, escalated disagreements, and Brian-needed decisions.

## Required Output Sections

### Consensus Table
| Item | Consensus |
|------|-----------|

### Disagreements (Escalated to Brian)
| Issue | Position A | Position B |
|-------|-----------|-----------|

### Action Items (This Week)
| # | Action | Owner | Deadline |
|---|--------|-------|----------|

### Brian Decisions Needed
Numbered list of binary decisions Brian must make.

### Database Evidence Appendix
Raw query results that informed the deliberation.

## Example: Aug 8, 2026 — Altair ↔ Monetization Specialist

See `/home/successbrian/.hermes/profiles/altair/reports/huddle_altair_monetization_2026-08-08.md` for the full report.

Key outcomes from that session:
- Content → Real Estate → Affiliate → DealsDesk → Oliabo priority stack
- 3-line Telegram revenue report starting Monday
- One article published this week via 4-step fast-publish (kill 11-step pipeline)
- DealsDesk frozen until Buy Score proves profitable
- Velocity adoption (not infrastructure) is the #1 blocker

## Pitfalls

- **Define all jargon on first use.** Brian corrected this Aug 8: "I do not know what DIDs is." Every acronym (DIDS, MSV, SBOS, A2A) must be spelled out and explained in one sentence the first time it appears in any huddle output. If Brian has to ask what something means, the explanation came too late.
- **Don't deliberate without data.** Always query the live database before forming opinions. The velocity_metrics table showing all zeros for Jul 27 was the key finding that shaped the entire huddle.
- **Distinguish theoretical from proven revenue.** blog_manager.ideas has $675K/mo in theoretical targets. Actual velocity_events content revenue: $533 total. Call out the gap.
- **Escalate disagreements cleanly.** Altair and VP disagree on a specific item → put it in the "Disagreements" table with both positions → Brian decides. Don't try to resolve everything in-huddle.
- **Action items need owners and deadlines.** "Fix velocity alerts" is vague. "Altair: Fix velocity alert thresholds (remove buy_score_pass_rate from non-marketplace streams) — Today Aug 8" is actionable.
- **Aggregated metrics lie.** Never report revenue/profit numbers from summary tables without cross-checking raw events for test data. See `references/data-verification-pattern.md`.
