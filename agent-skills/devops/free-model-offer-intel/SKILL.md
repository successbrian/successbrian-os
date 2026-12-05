---
name: free-model-offer-intel
description: Early detection of free AI-model offers via OpenRouter API.
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Free Model Offer Intel — Early Detection

## The keystone signal (single most valuable feed)

`GET https://openrouter.ai/api/v1/models` (no auth) returns every model with
pricing. Any model with a `:free` suffix OR `$0` prompt+completion pricing is a
free offer that just went live. OpenRouter is where ALL inference providers'
free tiers surface first (15-60 min). This one endpoint catches ~every
free-model offer — it already lists `minimax/minimax-m3:free` and
`minimax/minimax-m2.7:free`.

## Speed ladder (where offers surface first)

- 0-15 min: X/Twitter + Discord #announcements (founder/DevRel posts)
- 15-60 min: OpenRouter directory + Hacker News
- 1-4h: r/LocalLLaMA
- 12-24h: GitHub "free-for-dev" repos
- 24-48h: newsletters (TLDR AI, Ben's Bites)

## Key facts

- "Free" on prepaid clouds (GMI Cloud etc.) = free TOKEN PRICING only; the
  platform still requires a funded account ($50 initial deposit on GMI) before
  serving any request. The SAME models are usually `:free` on OpenRouter with
  no deposit gate — route through OpenRouter instead of paying the deposit.
- Free routes carry rate limits; "free" is not unlimited volume.
- Providers announce on: blog/newsroom (canonical), X, Discord (fast); email,
  LinkedIn (slow, 2-24h). Earliest pre-announcement signal = Hugging Face
  weight uploads + GitHub SDK changes (before the marketing page).
- Fast X accounts: @_akhaliq (Ahsen Khaliq, every HF drop in minutes),
  @bartowski (GGUF quants), @openrouterai, @bindureddy. YouTube: Matthew Berman,
  Fahd Mirza, WorldofAI.

## Built scout

`/home/successbrian/scripts/free_model_scout.py` — mirrors crypto_intel_scout.py
pattern (deterministic, cron, ecosystem_central DB). Sources: OpenRouter
(keystone), Hugging Face newest, Hacker News Algolia, Reddit (best-effort,
403-blocked from datacenter IP). Tables: public.free_model_offers /
free_model_intel_log / free_model_scout_runs. Pushes high-severity new free
routes to public.knowledge_bridge (target 'all'). Cron: */30 * * * *.

## Discovery → Fallback Use (the loop closed, fleet-wide Aug 26)

`/home/successbrian/scripts/free_fallback_refresh.py` wires discovery into the
fleet's ACTUAL fallback chain. It fetches the live free-model catalog, ranks it
(kilo-auto/free first, then concrete reasoning/coding models by context length),
and rewrites the canonical `fallback_providers` in EVERY profile's config.yaml
(all 44 profiles under ~/.hermes/profiles/*/config.yaml) — with a timestamped
backup + YAML validation per profile. Run daily; do not retain the old 30-minute
cron cadence. Idempotent (no-op when a profile's chain is already current).

Key transport facts (verified live Sep 10, 2026):
- The working free-model transport is `https://kilo.ai/api/gateway`
  (OpenAI-compatible, NO API key).
- The canonical daily refresher probes the live catalog and writes the chain; do not hardcode retired MiniMax-free IDs.
- The OpenRouter API key in .env is a PLACEHOLDER (`<PUT_YOUR...>`), so
  `provider: openrouter` fallback entries are broken — route through kilocode
  (`kilocode` provider, base URL `https://kilo.ai/api/gateway`) instead, which needs no key.

Effective chain (verify `hermes fallback list`; DeepSeek primary when healthy):
Ollama `qwen2.5:7b` → `kilo-auto/free` → live health-ranked Kilo free models.
The exact ranked list changes daily; read the shared catalog instead of hardcoding it.

Full docs: /home/successbrian/scripts/README_free_model_scout.md

## Pitfalls

- Reddit .json and pullpush.io are BOTH agent-hostile (403/429) from datacenter
  IPs. Use HN Algolia (`hn.algolia.com/api/v1/search_by_date`, no auth) as the
  community surface instead.
- psycopg2 can't adapt a raw Python dict into a JSONB column — json.dumps()
  before the INSERT (see log_scout_run in the scout).
- Google Search grounding (googleSearch tool) returns 429 on the free tier; the
  bare model works. Only -flash models remain; "Pro" is deprecated.
