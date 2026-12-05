# Fridley Intelligence Stack — Full Room-by-Room Architecture

## Overview (Designed Jul 21, 2026)

The Fridley home presence system goes beyond simple "home/away" detection. Every major room gets mic+speaker+camera to detect Brian's state:

```
Brian wakes → mic hears snoring stop, camera sees movement → AWAKE
Brian on stairs → camera tracks body, face match → HEADING_DOWNSTAIRS
Brian in kitchen → briefs compiled, queued → PREPARING
Brian at desk → brief delivered (voice + Telegram) → AT_DESK
Brian on couch → gaming/movie detection → RECREATING
Brian in bed at night → snoring + stillness → SLEEPING
```

## Room-by-Room Layout

| Room | Devices | Detection | State |
|------|---------|-----------|-------|
| **Bedroom** | Mic, speaker, camera | Sleep/wake, snoring, movement | SLEEPING → AWAKE |
| **Stairs** | Camera | Person detection, face match, direction | HEADING_DOWNSTAIRS |
| **Kitchen** | Mic, speaker | Brief prep phase, coffee sounds | PREPARING |
| **Living Room** | Mic, speaker, camera | Gaming (AOE), movie watching, reading, guests | RECREATING |
| **Dining Room** | Mic, speaker | Guest detection — full silence if others present | GUEST_MODE |
| **Basement/Office** | Mic, speaker, camera | Desk presence — full interaction mode | AT_DESK |

## Camera State Detection Per Room

- **Bedroom**: horizontal, still, eyes closed, dark → SLEEPING
- **Stairs**: vertical, moving downward, face match Brian → HEADING_DOWN
- **Living Room couch**:
  - Reclined, eyes on screen, still → WATCHING (don't interrupt)
  - Leaning forward, rapid hand movements → GAMING (zero interruptions)
  - Horizontal, resting → NAPPING
  - Sitting with another person → GUEST_MODE (full silence)
- **Office desk**:
  - Upright, hands on keyboard → WORKING (brief ready)
  - Leaning back, on phone → CHATTING (Telegram mode)
  - Empty chair → AWAY

## Hardware Per Room (Budget Build)

- ESP32-S3 + I2S mic + small speaker: ~$35/room
- Wyze Cam v3 (RTFX firmware) or ESP32-CAM: ~$30/room
- Cat6 back to rack (POE)
- All processing on rack — rooms are just dumb sensors

## The "Not Today" Signal

Brian can declare a day off by:
- Saying "not today" / "day off" to the voice system
- Staying on the couch for 20+ min after waking
- Sleeping past 11am
- Wearing lounge clothes at desk time

When detected:
```
→ STATE: DAY_OFF
→ All agents: hold briefs, emergency-only reporting
→ No Telegram buzzes, no voice briefings
→ Mavity handles everything autonomously
→ Next morning: "Yesterday was day off. Here's what accumulated."
```

## Morning Flow (Full)

```
06:30 — Snoring stops, movement in bed
  → STATE: AWAKE
  → Agents: "Prepare overnight briefs"

06:32 — Camera sees Brian on stairs, face match 98%
  → STATE: HEADING_DOWNSTAIRS
  → Voice queue: prepare greeting

06:34 — Kitchen sounds (coffee maker, cabinets)
  → Briefs finalized, queued

06:36 — Camera sees Brian sit at desk
  → STATE: AT_DESK
  → Voice: "Good morning Brian. [weather]. [traffic]. [N] meetings today. Briefing?"
  → If yes → voice reads top 3 → Telegram delivers full
  → If no / day off → "Okay, queued. Say 'brief me' when ready."

Optional: Brian says "brief me" from anywhere
  → Same pipeline, delivered via speakers in whatever room Brian is in
```

## Voice Interaction Layer

Requires:
- Wake word engine (Porcupine / openWakeWord): "Hey Rack" or "Hey Brian's Empire"
- Speech-to-text: Whisper / faster-whisper (rack-local)
- Intent resolver: map phrases to actions
- Text-to-speech: Piper / Edge TTS / ElevenLabs
- Smart home control: turn lights on/off, scenes
- VoIP/email/text integration (future)

Capabilities (when fully built):
- "Brief me" → compile and deliver
- "Call [name]" → VoIP via Google Voice
- "Email [name] about [subject]" → compose and send
- "Text [name] [message]" → SMS/Telegram
- "What's my calendar" → read events
- "I had an idea about [topic]" → intel ingestion → Router Agent
- "Tell [agent] to [do thing]" → A2A message to specific agent
- "Turn off the [room] lights" → smart home command
