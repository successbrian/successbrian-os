---
name: convention-presentation-prep
description: Convention talks and public speaking prep.
version: 1.0.0
author: Brian
category: productivity
tags: [public-speaking, convention, presentation, talk, keynote]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Convention Presentation Preparation

**Trigger:** Preparing ANY talk, presentation, keynote, or performance for a convention, conference, or public event. Includes both speaking and performance (live demo, musical performance, etc.).

**Authority:** Brian defines content direction. Altair structures, schedules, and tracks.

---

## Talk Structure Template

Standard 30-45 minute format (adjust proportions as needed):

| Section | Time | Purpose |
|---------|------|---------|
| **Intro: Who am I + the ecosystem** | 5 min | Establish credibility, context |
| **Core concept / live demo** | 10 min | Prove the thesis in real-time |
| **Deep dive: architecture or process** | 10 min | Show how it works, why it works |
| **Real results / evidence** | 10 min | Revenue, metrics, outcomes |
| **Future vision** | 5 min | Where this goes next |
| **Q&A** | 5 min | Audience engagement |

**Core message formula:** "I built [real thing] from scratch. Not theory. Not research. [Proof point]. [Benefit to audience]."

---

## Content Pipeline

### Pillars (3-6 topics)
Define 3-6 recurring content themes that map to your talk topics. Example from SBOS:
- AI Agents in Production (not theory)
- Hermes + SBOS Architecture
- Graph-based Orchestration (not trees)
- Revenue-generating Agents
- Multi-node Fleet
- Kilo Code + Vibe Coding

### Channels
- **Long-form:** Medium/Substack (bi-weekly)
- **Short-form:** Twitter/X (daily)
- **Professional:** LinkedIn
- **Live:** Convention talks (quarterly)
- **Audio:** Podcast appearances (monthly)
- **Visual:** Demo videos (as needed)

### Cadence Rule
**Content feeds talk → talk amplifies content.** Every talk should reference recent content. Every piece of content should foreshadow future talks.

---

## Preparation Timeline

Standard prep cycle (target: 6-9 months before event):

| Phase | Timing | Deliverable |
|-------|--------|-------------|
| **Outline** | 6 months out | Core message + 3 blog posts |
| **Deck + Demo** | 5 months out | Slide deck + live demo script |
| **First rehearsal** | 4 months out | Full run-through, timed |
| **Proposal** | 4-5 months out | Submit speaker proposal (check deadline!) |
| **Polish** | 2-3 months out | Refine based on feedback |
| **Final rehearsals** | 1 month out | Dress rehearsal with all tech |
| **Event** | Day of | Deliver |

**⚠️ Convention speaker proposals often close 6-9 months before the event. Verify deadlines immediately.**

---

## Milestone-Based Tracking

Track in `public.brian_goals` (category: skill_learning). Milestones should be:
- Specific deliverable (not "practice talk")
- Dated target
- Binary completed/not_completed

Example:
```json
[
  {"name": "Define core message + 3 blog posts", "completed": false, "target_date": "YYYY-MM-DD"},
  {"name": "Build slide deck + demo script", "completed": false, "target_date": "YYYY-MM-DD"},
  {"name": "First full rehearsal (30-45 min)", "completed": false, "target_date": "YYYY-MM-DD"},
  {"name": "Submit speaker proposal", "completed": false, "target_date": "YYYY-MM-DD"},
  {"name": "SPEAK at [Event Name]", "completed": false, "target_date": "YYYY-MM-DD"}
]
```

---

## Event Documentation

Create an event-specific reference doc at:
`/home/successbrian/console-room-YYYY-MM.md` or
`/home/successbrian/[event-name]-YYYY-MM.md`

The doc should include:
- Dates, venue, format (hybrid/in-person/remote)
- Talk structure and slot (if known)
- Venue context (tech specs, mic setup, screen size)
- Costume/appearance concept (for conventions)
- Backing tracks, demo environments, backup plans

---

## Performance Events (Non-Speaking)

For musical/demo performances (not slides):
- Structure as "phased learning path" (see skill: `songs-as-goals` pattern)
- Backing tracks provide safety net for live performance
- Costume/appearance is part of the package
- Audience-generated content (photos/video) — no production burden on performer

---

## Pitfalls (Learned)

| Pitfall | Consequence | Prevention |
|---------|-------------|------------|
| Not checking speaker proposal deadline | Missed opportunity | Check immediately when event is identified |
| Over-engineering the talk structure | Analysis paralysis | Use template above, adjust later |
| Building slides before core message | Weak narrative | Core message FIRST, then slides |
| Practicing alone without recording | Blind spots | Record every rehearsal, review immediately |
| Treating talk as "academic lecture" | Audience disengagement | Practitioner voice: "I built this" not "Researchers found" |
| Assuming tech will work | Live failure | Always have backup plan (slides w/o demo, demo w/o slides) |
| Scheduling multiple prep goals at full intensity | Burnout | Stagger start dates; max 4 active prep goals simultaneously |
| Forgetting the "why" | Generic presentation | Core message must connect to audience benefit |

---

## Related Goals Pattern

Multiple SBOS goals can feed into one event. Example (Console Room 2027):
- Guitar performance (3.5 hrs/week)
- AI Talk (4 hrs/week)
- Public speaking foundation (2.5 hrs/week)
- AI public presence content (3 hrs/week)

**Total active prep: 13 hrs/week across all goals.** Stagger intensity — front-load content + outline, back-load rehearsals.

---

## Support Files

This skill ships with event-specific reference docs. See:
- `references/console-room-2027-event.md` — Console Room event details
- `references/talk-structure-template.md` — Reusable talk skeleton