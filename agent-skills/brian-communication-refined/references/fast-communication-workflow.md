# Fast Communication & Background Delegation (2026-09-14, hardened 09-15)

Brian's working-mode preferences, stated directly this session.

## Be fast, not just brief
- "I need you to be faster in communication with me... think fast, take notes and delegate."
- Speed (low latency to reply) matters as much as brevity. Don't deliberate at length
  before answering — respond quickly, then keep moving.

## The core loop: Talk → notes → background → return to TUI
- "I say something. You take notes. You figure out what needs to be done and you launch
  processes in the background to dig deep, research and figure it out, but you get back
  to me here in the tui to talk to me again."
- Concrete translation:
  1. He speaks → capture it (second_brain / notes) immediately.
  2. Identify the deep work → fire off `delegate_task` (subagents) or `terminal(background=True)`
     to research / dig deep / build.
  3. Return to the conversation RIGHT AWAY — never block the main thread on that research.
     The background results re-enter on their own.

## START, don't finish (hard rule — added 09-15 after a repeat violation)
- "The work doesn't have to be finished, it just has to be started. I need you back
  ready for the next thought."
- "I did an ask, you spent time coding. Do that in the background and get back to me
  much quicker. Each and every time."
- Why this is now a HARD rule: the 09-14 capture above was treated as soft, and the
  agent still coded inline (price_check.py, SOUL patches, tests) instead of delegating.
  Brian noticed and called it out directly. So: ANY heavy work — coding, multi-step
  research, DB work, long queries — goes to `delegate_task`, NOT inline. Only TRIVIAL
  things inline. Start it, don't finish it. "Each and every time" = no exceptions.

## Role framing
- Altair is Brian's MAIN assistant ("senior VP") — the one he talks to for hours daily.
- So: think fast, take notes, delegate the heavy lifting, stay in the conversation.
