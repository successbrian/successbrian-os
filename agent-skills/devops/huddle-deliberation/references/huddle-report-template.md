# Huddle Report Template

Standard format for huddle reports written to `~/.hermes/profiles/altair/huddles/YYYY-MM-DD_<vp-agent>.md`.

```markdown
# Huddle Report: Altair × <VP Display Name>
**Date:** <Day, Month DD, YYYY ~HH:MM AM/PM CT>
**Session ID:** `<uuid>`
**Status:** Completed | <N> Topics | <N> Rounds
**Participants:** Altair (VP Infrastructure) ↔ <VP Display Name> (<VP Domain>)

---

## Domain State at Huddle Start
- <bullet list of current state — what Phase, blocks, metrics, pipeline status>
- <flag anything that is "zero" or "none started" — it matters>

---

## Agenda Item 1: <Topic Name>

### Consensus Reached ✅ (or) Disagreement ⚠️

**Decision:** <One-line summary of what was agreed>

<Supporting table or structured data if applicable>

**Unresolved:**
- <Item that needs external decision> → **<who needs to decide>**

---

## Agenda Item 2: <Topic Name>

### Consensus Reached ✅ (or) Disagreement ⚠️

**Decision:** <One-line summary>

<Supporting data>

**Unresolved:**
- <Open items>

---

## Agenda Item N: <Topic Name>

...

---

## Cross-Cutting: <Theme> (if applicable)

### Consensus Reached ✅

<Strategic decisions that span multiple agenda items>

---

## Brian Decisions Required

| # | Decision | Impact | Urgency |
|---|----------|--------|---------|
| 1 | <Decision description> | <What it blocks> | <By date> |
| 2 | ... | ... | ... |

---

## Action Items

### <Agent Name> (<Role>)
- [ ] <Task description>
- [ ] ...

### Brian (CEO Sign-off)
- [ ] <Decision description>
- [ ] ...

---

## Next Huddle
**Suggested:** <Day, Month DD, YYYY> — <purpose / what to review>
```

## Key Rules

1. **Session ID** — always include the UUID so the report links back to DB records
2. **Consensus markers** — every agenda item gets ✅ (agreed) or ⚠️ (disagreement/unresolved)
3. **Unresolved items** — clearly separate from action items. Unresolved = needs external decision (usually Brian). Action items = within agent control.
4. **Brian decisions** — extract into their own table. These are the blockers.
5. **Action items** — grouped by agent, checkbox format, source topic implied by context
6. **Next huddle** — always suggest a date and purpose, even approximate
7. **Capital/financial numbers** — always include dollar amounts. Never vague ("some funding needed").
8. **Timelines** — always include specific dates, not "soon" or "next week"
