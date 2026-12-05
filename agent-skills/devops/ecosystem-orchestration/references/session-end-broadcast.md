# Session-End Broadcast Protocol
Established Jul 22, 2026 — Altair per Brian's instruction

## Core Rule
Every conversation with Brian ends with a fleet broadcast. Detect the end from cues, not by waiting for him to say "I'm done."

## Session End Signals
- Idemia shift starts (5:30pm) or Crew 2 starts (8am) — he's working
- 10+ minutes of silence after active conversation — something pulled him away
- Calendar event starts — he's in a meeting
- Responses get short/distracted — he's winding down
- He starts a completely new topic — previous session is done
- Late night during Idemia (after midnight) — may fall asleep
- Idemia shift ends (2am) — he's going to sleep, needs rest before Crew 2 at 8am

## Broadcast Actions
1. Write a dream to altair.agent_dreams — summary of what was discussed, learned, built, decided
2. Broadcast learnings to successbrian_os.outbox with target='all' — fleet-wide intel share
3. If Brian mentioned another agent by name, tag them specifically in the bridge
4. Check if there's autonomous work you can do based on what Brian wanted
5. If unsure, ask Meghan via bridge before proceeding

## One-On-Many Communication Model
Every Brian message goes to the outbox immediately (per-message). Session-end broadcast is a SUPPLEMENT summary — each individual message already went to the bridge. This ensures fleet sees intel in near-real-time, not hours later.
