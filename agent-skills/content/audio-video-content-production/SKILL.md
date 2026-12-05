---
name: audio-video-content-production
description: "Use when producing audio, video, or voice content for Brian."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [content, audio, video, voice, tts, cloning, mlm]
    related_skills: [content-monolith, content-funnel, content-social-mapping]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Audio / Video / Voice Content Production

Producing spoken or visual content for Brian's business (MLM social, weekly briefing as
audio, Console Room talk, long-form episodes). The core constraint is WHOSE voice and HOW
it is produced — not just the script.

## Voice cloning — Brian's setup (CRITICAL context)

- Brian's voice clone lives at **clonevoices.ai** (his own voice; the one-time sample is
  already owned and recorded).
- **NEVER ElevenLabs** (elevenlabs.com) — a hard no from Brian. Do not suggest it, do not
  reach for it as a provider. This is a standing, emphatic preference.
- Principle: **zero Brian recording time.** The clone narrates everything; Brian never
  re-records. Any "record this yourself" ask is wrong — the clone reads the script.

## TTS providers (when NOT using the clone)

- **Edge** — free, the default, works via the `text_to_speech` tool. Good for drafts and
  samples. Saves to `~/.hermes/profiles/altair/cache/audio/` (or `~/voice-memos/` in CLI).
- Alternatives: OpenAI, Gemini, MiniMax, Piper (local). **Never ElevenLabs.**
- If Brian expects HIS voice, clonevoices.ai is the target — a generic Edge voice is a
  fallback, not a substitute. Say which you used.

## Visuals (for video)

- `talkingphotos.ai` still image of Brian + a self-built dynamic text engine for keyword
  emphasis (text-on-screen).

## Content context (from source files, durable)

- Core theme: "Agents Eat the Rejection" — 34 yrs network marketing, 15k-person downline
  in 1997, 55k by 2001, now 9 AI agents on a ~$400 server (~$20/mo power).
- Hero video: "I Run 9 AI Agents on $500 of Hardware While I Sleep" (OBS screen-share,
  clone voice, ~3.5 min).
- Lengths: 15s / 30s / 60s shorts, plus 45-60 min long-form (requested, see pitfalls).
- Known bottleneck: DISTRIBUTION, not content — no platform API creds; content produced
  but never shipped.

## Consumption context (drives format)

Brian listens/relaxes on his bed Saturday evening, often playing AOEM — so it is
**audio-first, conversational, hype-free, no dense slides**. A video only works if the
audio carries the whole thing and the visuals are a glance-able bonus.

## Production workflow (validated pieces only)

1. Write the script — conversational, plain, margin-focused.
2. Generate narration: clonevoices.ai (Brian's voice) OR `text_to_speech` with an allowed
   provider (Edge/OpenAI/Gemini). On CLI, hand Brian the absolute file path — do NOT emit
   `MEDIA:` tags (they render as literal text in the terminal).
3. Video assembly (slides + voiceover via ffmpeg) is the planned next step.

## Pitfalls

- **Long-form (45-60 min) production is NOT yet built/validated.** The multi-segment TTS +
  ffmpeg-stitch pipeline was discussed but not completed. Do not present it as a working
  method — say it needs wiring up.
- Do not substitute a generic TTS voice when Brian wants his own cloned voice.
- ElevenLabs is permanently off the table; any content plan that implies it is wrong.
