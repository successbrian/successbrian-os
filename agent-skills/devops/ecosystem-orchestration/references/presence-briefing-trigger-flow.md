# Presence → Briefing Trigger Flow

The presence state machine (see `presence-detection` skill) and the briefing pipeline
(see `briefing-pipeline` skill) work together to deliver the right intelligence
at the right time.

## Trigger Chain

```
STATE: SLEEPING
  → Agents: full autonomy, compile overnight results
  → Brief queue: being compiled

STATE: AWAKE (snoring stops)
  → Agents: "Brian is awake. Prepare your briefs."
  → Brief queue: finalized with all overnight data

STATE: HEADING_DOWN (footsteps on stairs, face detected)
  → Brief queue: formatted and queued for delivery
  → Voice greeting prepared
  → Weather + traffic fetched

STATE: AT_DESK (sits at workstation)
  → Briefing delivered:
    a) Voice TTS: greeting + top 3 + one question
    b) Telegram: full structured brief
  → State: brief_delivered

STATE: MEETING (calendar event + at desk)
  → Brief queue: paused
  → New briefs held until MEETING → AT_DESK

STATE: AWAY
  → Brief queue: compiled but not delivered
  → Held until next HOME → AT_DESK

STATE: DAY_OFF
  → Brief cancelled
  → Recovery brief next day: "Yesterday was off. Here's what accumulated."
```

## Related Skills

- `presence-detection` — the state machine that triggers briefings
- `briefing-pipeline` — what content gets delivered and how
- `ecosystem-orchestration` — the daily rhythm and agent coordination
