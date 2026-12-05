---
name: audio-production
description: "Use when producing voice audio or TTS for the ecosystem."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [audio, tts, voice-cloning, clonevoices, budget, content]
    related_skills: [weekly-briefing, content-funnel, knowledge-organization]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Audio Production (voice cloning + TTS routing)

Two-engine strategy (Brian directive 2026-09-14): CloneVoices.ai for Brian's voice
(premium, capped), local open-source TTS for everything else (unlimited).

## Engines

| Engine | Voice | Limits | Use for |
|--------|-------|--------|---------|
| **CloneVoices.ai** | Brian's clone | 290 min/day + 50 req/day (lifetime deal) | public/brand content: video voiceovers, public podcast, promo reach-outs |
| **Local TTS** | generic (Piper/Coqui/KittenTTS) | unlimited | training consumption, drafts, bulk, internal |

## Hard rule

NEVER use ElevenLabs (elevenlabs.com) for any TTS/audio — hard no from Brian, do not
suggest. (The hermes config still carries a dormant `elevenlabs` block with a voice_id;
it is never used.)

## Budget enforcement (CloneVoices caps)

- MAX 290 min (4h50m) audio generation/day, MAX 50 requests/24h.
- MUST calculate projected duration + request count BEFORE executing any audio workflow.
- If over either cap: halt, prioritize highest-leverage, hold the rest until the 24h reset.
- Planner: `python3 /home/successbrian/scripts/audio_budget.py --jobs jobs.json` (each job
  carries `engine: clonevoices|local`, `word_count` or `duration_min`, `priority`).
  Only clonevoices jobs count against the caps; local jobs are free.
- ~140 words/minute is the conservative duration estimate.
- Unknown: CloneVoices per-request max duration — chunk long-form accordingly.

## Voice cloning goals

Brian's clone lives at clonevoices.ai (one-time voice sample ALREADY owned). Goal = zero
Brian recording time. Visuals: talkingphotos.ai still + self-built text-on-screen keyword
engine. Lengths: 15s/30s/60s shorts + 45-60min long-form. Authoritative detail lives in
second_brain entry `brian-voice-cloning-goals` and `clonevoices-budget-constraints`.

## Local TTS options on K11-Alpha

- **espeak-ng** — installed, robotic (low quality).
- **KittenTTS** — hermes-configured (`kittentts` provider, KittenML/kitten-tts-nano-0.8-int8).
- **Piper** — NOT installed; the standard local TTS (fast, decent quality, CPU). Install first.
- **Coqui XTTS-v2** — NOT installed; supports LOCAL voice cloning (could reduce CloneVoices
  dependency for high-volume content). Follow-up after Piper.

## Pitfalls

- Audio generation for the weekly briefing podcast is a CloneVoices consumer — budget it in
  the same plan as promo clips, don't treat them as separate budgets.
- "Local" does NOT include Edge TTS (`edge` provider is free but cloud, not local).
