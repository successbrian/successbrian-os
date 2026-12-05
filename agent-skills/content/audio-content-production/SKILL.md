---
name: audio-content-production
description: "Use when producing audio for the ecosystem."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [audio, tts, clonevoices, voice, podcast, budget]
    related_skills: [intel-drop, content-funnel]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Audio Content Production

How the ecosystem generates spoken audio — voiceovers, intel drops, podcast
chunks, promo reach-outs, and training audio. Governs which engine to use,
how to budget against hard caps, and which TTS providers are allowed.

## Two-engine routing (the core rule)

| Engine | Voice | Limit | Use for |
|--------|-------|-------|---------|
| **CloneVoices.ai** | Brian's cloned voice | SCARCE — 290 min/day + 50 requests/day (lifetime deal) | Public/brand content: video voiceovers, public podcast, promo reach-outs |
| **Local open-source TTS** | Any (not Brian) | UNLIMITED | Training, drafts, bulk, internal |

Only CloneVoices.ai jobs count against the daily budget. Local jobs are free.
A job's `engine` field ("clonevoices" or "local") drives the split.

## CloneVoices.ai budget caps (hard)

- MAX **290 minutes** (4h50m) audio per day.
- MAX **50 generation requests** per 24h.

MUST calculate projected duration + exact request count BEFORE executing any
audio workflow. If the queue exceeds either cap: halt, prioritize
highest-leverage jobs, hold the rest until the 24h reset. Never crash
mid-generation on a high-volume day.

## Budget planner

Run `python3 /home/successbrian/scripts/audio_budget.py --jobs <file>` before
generating. jobs.json entries: `{"name", "word_count"|"duration_min",
"engine", "priority"}`. It reports the clonevoices-vs-local split, remaining
budget, and FITS/OVER. `--selftest` verifies the caps logic.

## TTS provider options

- **CloneVoices.ai** — Brian's voice (the one-time sample is owned). Scarce.
- **Edge** (Microsoft neural) — free, cloud, default Hermes voice (`en-US-AriaNeural`).
- **OpenAI / Gemini / MiniMax / xAI / Mistral** — cloud, per-provider voices.
- **Local**: Piper (quality, CPU), Coqui XTTS-v2 (can clone voice LOCALLY),
  KittenTTS (nano int8, Hermes-configured), espeak-ng (robotic, last resort).

## Hard rule

**NEVER ElevenLabs** (elevenlabs.com) — permanent hard no from Brian. Do not
suggest it, even as a fallback. If an ElevenLabs config block appears in Hermes
config, leave it dormant — never invoke it.

## Word-to-duration

~140 words/minute (conservative). A 3-10 min intel drop = ~400-1400 words.
Long-form (45-60 min) = ~6000-8000 words; chunk into a few requests rather than
many tiny ones to stay under the 50-request cap.

## Delivery

Intel drops push to the private Hiro.fm podcast feed via our own custom API
client (NO Pabbly/Zapier/n8n — vibe-code our own). See the `intel-drop` skill
for the pipeline. Otherwise write the MP3 locally and hand off the path.

## Pitfalls

- **Check the budget first.** Generating 20 x 2.5-min chunks burns 20 of the 50
  daily requests; prefer fewer, longer generations.
- **Public vs training routing.** Only Brian's voice (CloneVoices.ai) goes
  public; everything else can use free/local TTS.
- **psycopg2 literal `%`** — any `ILIKE 'foo%'` in a parameterized query must be
  `'foo%%'` or it raises `IndexError: tuple index out of range`.
