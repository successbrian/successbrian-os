---
name: public-positioning
description: "Use when shaping Brian's public visibility or brand."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [positioning, visibility, github, linkedin, personal-brand, strategy]
---

# Public Positioning & Visibility

How Brian builds public presence (GitHub, LinkedIn, content, interviews) without
leaking alpha or endangering his day job. Load before writing ANY public content,
drafting a LinkedIn/GitHub profile, or planning outreach to CEOs / JV marketers /
YouTubers.

## The three-track targeting (different discovery per audience)

- **CEOs (consulting/projects)** — found via search/content/referrals. Play: portfolio
  + writing + searchable proof. The GitHub repos + "built the cloud instead of renting
  it" story.
- **JV marketers (MunchEye launches, e.g. greenscreenguy)** — NEVER browse GitHub.
  Found via referrals + seeing a working tool + direct pitch. Play: one hero AI demo
  tool for a launch use-case (e.g. long video -> promo shorts + cloned voiceovers).
- **YouTube influencers (Matthew Berman + similar)** — find stories via X/HN/Reddit,
  not GitHub. Play: a VISUAL demo + a story-shaped narrative. Escalate mid-tier
  (10K-100K subs) first; big names are the destination, not the first step.

## The alpha vs pattern split (the core rule)

Share the RECIPE, never the RESTAURANT.
- **SHARE (public):** generalizable patterns — memory architecture, orchestration
  patterns, inference strategy (task decomposition + QLoRA), high-level SBOS story.
- **PRIVATE (never):** `liquidation_radar.py` + `dealsdesk.liquidation_signals` data +
  detector recipe; DealsDesk internals (grading/pricing/scrapers/suppliers/inventory);
  enrichment techniques; lead data; revenue figures; internal IPs/node names; SOUL.md
  schedule/detail.

## The story / hook

**Core thesis (Brian, 2026-09-14):** "AI isn't leverage. AI is a slight gain in
productivity. Using AI to build systems and automation is real leverage." — AI as a
tool makes you ~1.2x faster; AI building a 24/7 system is the real multiplier. The
leverage lives in the SYSTEM, not the model. This is the Infrastructure Plumber thesis
in one line, and the headline to lead with.

"Self-taught builder, bootstrapping from a day job, built an 8-agent AI business on a
~$1,600 machine he assembled himself — and the RAM is now worth more than he paid."

- Lead with PROOF, never with ranking ("I run X, here's how" — never "I'm top-N").
- One signature project done deeply, not ten shallow repos.
- Code + writing together — every repo gets a README that makes the problem obvious.

## Employment safety (HARD RULES)

Brian's day job (Crew 2 / Home Depot contractor) must never feel disparaged or
threatened. They ALREADY know he does AI outside work — this is about RESPECT, not
secrecy.
- NEVER state salary ($17/hr) or "underpaid" / "escaping" / "better than my job" framing.
- NEVER name the CURRENT employer (Crew 2 OR Idemia) on LinkedIn or any public forum —
  only PAST employers; be generic about the present ("a day job", "retail/contracting").
- Use "self-taught" (positive) NOT "no college degree" (deficit).
- Goal: the employer sees the work and RESPECTS it, never feels bashed. Ideally it
  reflects WELL on them (their employee does extraordinary things).

## Hardware cost (accurate, don't understate)

K11-Alpha (GMKtec K11): $497 barebones + $399 2TB Gen4 NVMe + $699 96GB DDR5 SODIMM
= **~$1,600 total**. NOT "$500" (understates 3x, reads as exaggeration). The RAM
appreciated — reinforces "own the asset, not the bill."

## Paperclip origin (honest framing)

NOT "based on Paperclip OS" (inaccurate + undersells). Say: "tried Paperclip, couldn't
get it running reliably, so I built my own on top of Hermes." The "couldn't get X
running, wrote my own" story is a strength, not a weakness.

## Making a repo public safely (pitfall)

Before flipping a repo public, remove private content from the git HISTORY, not just
the working tree — a later commit's parent still exposes old files. Recipe: split the
private layer into a separate private repo first, then `git reset --hard <pre-private-commit>`
+ `git push --force` to drop the private commit, then make public. (Used for
altair-senior-vp-agent vs altair-brain.)

## Repo layout (canonical)

- `successbrian-os` (public) — the SBOS story + architecture + generic code.
- `altair-senior-vp-agent` (public) — the customized Hermes fork (6 mods).
- `altair-brain` (private) — SOUL.md, skills, scripts (incl. liquidation radar).
- `second-brain-for-agents` (planned, public) — the memory architecture as standalone.
- Hero demo tool (planned) — visual + video-able; the unlock for all three tracks.

## Strategy doc

Full plan + 90-day timeline: `/home/successbrian/GITHUB-VISIBILITY-STRATEGY.md`
