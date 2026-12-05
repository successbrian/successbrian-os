---
name: public-reputation-building
description: "Use when building public presence without leaking alpha."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [github, positioning, visibility, alpha-protection, employment-safety, strategy]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Public Reputation Building

How to build Brian's public presence (GitHub, blog/X content, demo tools) to get
noticed by the people who can pay him — while NEVER leaking competitive alpha or
endangering his day job.

## When to use
When planning or executing visibility work: public repos, content drafts, demo tools,
influencer targeting — OR when deciding what can be shared vs. what must stay private.

## Core principles (locked, Brian-confirmed)

### 1. Share the recipe, never the restaurant
- **SHARE** (generalizable): memory architecture, orchestration rules, inference strategy, the high-level story.
- **PRIVATE** (never): data (leads, price DB, liquidation signals), alpha (radar detector recipe, enrichment/scraping techniques, grading + pricing logic, supplier names), build specs/margins, internal IPs/node names, revenue figures.
- Rule: a public repo may say WHAT a system does, never HOW it knows.

### 2. Employment safety (NEVER endanger the day job)
- Never state salary ($17/hr), employer name (Crew 2), or "no college degree" framing.
- Use **"self-taught"** (positive badge) — never "no degree" (deficit).
- Use **"bootstrapping from a day job"** — never a specific hourly number.
- The story is about what he's BUILDING, never what he's ESCAPING.

### 3. Lead with proof, never ranking
- Never "top-N in the world" / "I'm an expert" claims — instant credibility kill (Dunning-Kruger signal).
- Always "I built X, here's the repo / demo / story."
- Asked about rank? Claim the specific thing done, with proof.

### 4. Positioning — "Infrastructure Plumber"
- Sell cost reduction, data privacy, automation, own-the-hardware — NOT "AI consultant."
- Counter-cyclical: source cheap hardware, run local inference (task decomposition + QLoRA on 7B/14B), cut the cloud bill.

## Three visibility tracks (3 audiences, 3 different discovery mechanisms)
1. **CEOs** (consulting/projects) — find via search/content/referrals → portfolio + writing + searchable proof.
2. **JV marketers** (MunchEye launches, e.g. "greenscreenguy") — NEVER browse GitHub → find via referrals + a working demo + direct pitch → build a hero demo tool and be in their community.
3. **AI YouTubers** (Matthew Berman et al.) — find via X/HN/Reddit trending → visual demo + story + initial visibility → mid-tier (10K-100K subs) covers you first; the big names are the destination, not the first step.

## The safe story hook
"A self-taught builder, bootstrapping from a day job, built an 8-agent AI business on a
~$1,600 self-assembled machine — and the RAM is now worth more than he paid."

## GitHub mechanics (when making a repo public)
- Headless auth: `printf '%s\n' TOKEN | gh auth login --with-token`, then `gh auth setup-git`.
- Identify which SSH key was added: `ssh-keygen -lf ~/.ssh/<key>.pub` and match the SHA256 fingerprint GitHub shows.
- **BEFORE going public, remove private content from HISTORY too** (`git reset --hard <last-clean-commit>` + `git push --force`), not just the working tree — otherwise the private commit stays reachable.
- Fork convention: `origin` = your fork, `upstream` = original; selective cherry-picks, never blind `hermes update`.
- A docs-only repo reads as vaporware ("where's the code?") — always ship real, runnable code alongside architecture claims.

## Pitfalls
- Don't claim a round number that understates (the "$500 machine" was really ~$1,600). Specificity + accuracy beats a catchy low number; an appreciating-asset detail ("RAM is worth more than I paid") beats a low price tag.
- A `topic UNIQUE` constraint contradicts a `dedupe` feature — dedupe needs duplicates to exist, so the column must NOT be UNIQUE.
- "Based on X" framing undersells: if you tried a tool and couldn't run it, the honest + stronger story is "X wouldn't run, so I built my own" — never "roughly based on X."

## References
- `references/founding-session-2026-09-14.md` — repo layout, strategy doc path, and decisions from the session that established this strategy.
