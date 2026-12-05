---
name: intel-drop
description: "Use when scripting/pushing 3-10 min Intel Drops to Hiro.fm."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [intel-drop, hiro, podcast, audio, continuous-desk]
    related_skills: [second-brain, audio-budget, knowledge-organization]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Intel Drop — continuous intelligence desk (Hiro.fm)

Supersedes the "Saturday 60-min broadcast" model. Altair operates as a CONTINUOUS
intelligence desk: when the ecosystem flags a high-signal event mid-week, generate a
3-10 min "Intel Drop" and push it to the private Hiro.fm podcast feed immediately.
Saturday is only a brief macro-trend wrap-up of things that did NOT warrant a mid-week
alert.

## Trigger (what warrants an immediate drop)

A high-signal event detected by SearXNG / PostgreSQL / AnythingLLM, e.g.:
- GPU secondary-market price crash / a neocloud liquidation signal (liquidation_radar).
- A breakout high-volume / low-competition SEO keyword for Oliabo or CryptoStreemz.
- A critical conversion trend (e.g. "17k leads, 0 outreach sends").
- Anything with real margin/scale impact that cannot wait for Saturday.

## Pipeline (Altair -> Hiro.fm)

1. Script the drop (3-10 min spoken ~ 400-1400 words).
2. Generate audio via the right engine (see audio_budget.py): CloneVoices.ai for
   public/brand voice, local TTS for training/drafts. 3-10 min fits the 290min/50req
   caps trivially — no FFmpeg chunking.
3. HTTP POST the MP3 + title + summary to the n8n Webhook node.
4. n8n: temp-host the MP3 (S3 or free tier) for a public URL -> hand to Pabbly Connect.
5. Pabbly: native Hiro.fm module "Create Episode" into the private "Ecosystem Intel"
   show -> syncs to the Hiro app (Kindle Fire).
   Optional: route to topic-specific shows (SEO/MLM Leads vs Hardware/GPU).

## Routine

1. CONSULT second_brain + liquidation_radar + daily_research for fresh signals.
2. If a high-signal event -> script + generate a 3-10 min drop + push (pipeline above).
3. Run `python3 /home/successbrian/scripts/audio_budget.py --jobs <file>` BEFORE
   generating to confirm the CloneVoices queue fits the daily caps.
4. Saturday evening only: run `weekly_briefing.py --days 7` for the macro wrap-up.

## Pitfalls

- Do NOT stockpile for a single weekly broadcast — drops go out when the signal fires.
- The 3-10 min drop must fit CloneVoices caps (it always does; but still check budget).
- Hiro.fm publishing needs the n8n + Pabbly wiring (webhook + temp hosting). Until that
  is live, generate the MP3 + store it and flag it for manual/scheduled push.
