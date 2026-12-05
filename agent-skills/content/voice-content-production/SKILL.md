---
name: voice-content-production
description: "Use when producing audio/video/voice content for Brian."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [voice, audio, video, voice-cloning, tts, content, clonevoice]
    related_skills: [content-monolith, content-funnel, weekly-briefing]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Voice Content Production

How to produce spoken and visual content for Brian. The through-line: **Brian's own
cloned voice narrates everything** — not a generic TTS voice.

## Hard rule: NEVER ElevenLabs

**Never use elevenlabs.com for TTS, voice cloning, or audio. Hard no, do not suggest.**
Brian is emphatic on this. Do not offer it, even as a "quality upgrade." Use other
providers only (see below). The AGENTS.md "sag (ElevenLabs)" reference is stale and
must be ignored.

## Voice cloning setup

- **Provider: clonevoices.ai** (NOT ElevenLabs). Brian owns a one-time voice sample there.
- **"Zero recording time"**: the clone narrates everything; Brian never re-records.
  Scripts are written by agents, then read by his clone.
- If scripts reference "Brian's clone" or "clonevoices.ai", they mean THIS voice.
- Access is not yet confirmed as API vs paste-into-UI — ask before producing at scale.

## Visuals (for video)

- `talkingphotos.ai` — a still of Brian, animated.
- Self-built dynamic text engine for on-screen keyword emphasis.
- Short-form lengths in use: 15s / 30s / 60s shorts; long-form 45-60 min.

## TTS providers (non-ElevenLabs, roughly in preference order)

| Provider | Notes |
|----------|-------|
| Edge (Microsoft) | Free, default for quick samples; per-request char limits → chunk. |
| OpenAI / Gemini / MiniMax | Paid, higher quality, higher limits. |
| Piper | Local, offline. |

## Long-form production (45-60 min)

1. Write the full script (~6,000-8,000 words) segmented into sections.
2. Generate each segment as a separate TTS call (~2-3 min each).
3. Stitch into one file with ffmpeg.
4. Deliver the plain .mp3/.mp4 path — on CLI state the absolute path, never emit
   `MEDIA:` tags (those only resolve on messaging platforms).

## Distribution (the known bottleneck)

The content engine PRODUCES but does NOT ship. As of Aug 2026: 12 social posts queued,
0 published, no platform API creds (LinkedIn/X/Substack/Buffer/Publer all absent). The
one un-recorded asset is the hero video "I Run 9 AI Agents on $500 of Hardware While I
Sleep" (OBS screen-share, clone voice). When content is generated but not distributed,
flag the distribution gap explicitly — that is the real bottleneck, not production.

## Existing scripted assets (Aug 2026)

- "Agents Eat the Rejection" theme — 15s/30s/60s cuts
  (`social/2026-08-19/clone-voice-scripts.md`).
- Hero video script (`social/2026-08-14/hero-script.md`, ~3.5 min spoken).

## Pitfalls

- **Don't default to a generic TTS voice for Brian's content.** The goal is his clone
  voice (clonevoices.ai). A generic Edge voice is only a placeholder for quick samples.
- **Never ElevenLabs** — see the hard rule above.
- **Consumption context matters**: Brian listens Saturday evening while relaxing/gaming
  (bed, AOEM open) — no commute. Audio-first, conversational, no dense slides. A video
  only works if the audio carries the whole thing.
- **Confirm delivery channel + clone access before producing at scale** — API key vs
  paste-into-UI determines the whole pipeline.
