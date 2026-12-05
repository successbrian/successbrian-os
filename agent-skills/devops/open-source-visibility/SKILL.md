---
name: open-source-visibility
description: "Use when open-sourcing without leaking private content."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [github, open-source, visibility, positioning, security]
    related_skills: [github-repo-management, github-auth]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Open-Source Visibility — share without leaking the edge

How to build a public GitHub presence while keeping private/competitive content private.
Drives Brian's "get noticed" goal. Full strategy lives at
`/home/successbrian/GITHUB-VISIBILITY-STRATEGY.md` (also a `brian-fact` in the second brain).

## Core principle: share the recipe, never the restaurant

- **SHARE** — generic, reusable patterns: memory architecture, orchestration lessons,
  cost-reduction story. These get you found.
- **KEEP PRIVATE** — the alpha: deal-finding code, lead data, enrichment scraping,
  business schemas, revenue ops. Test: *"if a well-funded competitor got this, could
  they out-execute me?"* If yes → private.

The four moats that stay private forever: **DATA** (leads, people DB, signals), **ALPHA**
(detector recipes, scraping techniques), **EXECUTION** (configs, workflows, integrations),
**TACIT KNOWLEDGE** (second brain, lessons, brian_decisions). Sharing the recipe builds a
**fifth moat — reputation** — without weakening the first four: you become easier to FIND,
not easier to CLONE. A reader can imitate the pattern but still needs the data, the
technique, the kitchen, and the instinct — all from zero.

## The footer-credit flywheel ("Powered by X")

When the shared thing is a CMS / engine / framework that OTHER people build ON
top of, bake a default footer credit into its template: `Powered by <Name>` →
your main site. Every adopter's site becomes a backlink + brand signal back to
you. This is how WordPress won — "Proudly powered by WordPress" sat on a third
of the web. It is the single best reason to open-source an engine (vs. keeping
it private).

- **Default ON, removable via a config flag** (e.g. `show_attribution`). Forced =
  adoption stalls; default-on-but-removable = ~90% of people leave it in.
- **No footprint risk** — these are third-party attribution links, not a
  self-made network. (Contrast: linking your OWN sites to one hub IS a footprint
  Google's site-reputation updates tie together — keep those off.)
- **Honest expectation** — Google devalues "powered by" footer links as raw
  ranking juice. Their real value is brand + referral traffic + the adoption
  flywheel, which compounds harder than a stack of low-value links.
- **Needs a NAME** — "Powered by X" only works with a memorable X.

## CRITICAL: git history leaks when a repo goes public

`gh repo edit <owner>/<repo> --visibility public` exposes the **entire git history**, not
just HEAD. A commit that once added a secret (SOUL.md, IPs, tokens) is still reachable
after you `git rm` it. This bit us: private content committed to a fork stayed in history
until scrubbed.

Safe sequence to take a repo public:
1. Push private content to a separate PRIVATE repo first (so it's not lost).
2. Scrub the private commits from history:
   ```
   git reset --hard <commit-before-private-content>
   git push origin main --force
   ```
3. `gh repo edit <owner>/<repo> --visibility public`
4. Verify nothing sensitive is reachable:
   ```
   gh api repos/<owner>/<repo>/contents --jq '.[].name'
   git ls-remote --tags origin        # tags leak too — check them
   ```

**Fork caveat — don't panic on upstream fake keys.** A fork's history includes the UPSTREAM
repo's commits, which ship fake `sk-...` keys in test fixtures. A generic
`sk-[A-Za-z0-9]{20,}` grep over a fork's history false-positives on those (a Hermes fork
showed 41 "hits", none real). Verify against YOUR actual key prefix instead:
`git log -S '<your-real-prefix>' --all --oneline` — empty output = clean, regardless of the
generic `sk-` count.

## Auth gotcha

An SSH key can `git push/pull` but **cannot create repos** — repo creation is API-only.
To create repos headlessly: `gh auth login --with-token` (PAT with `repo` scope), then
`gh auth setup-git`, then `gh repo create <name> --public/--private`.

## What is NOT a secret (don't over-classify)

Only actual credentials are secret (API keys, passwords, private-key blocks, bearer
tokens). **Metrics are shareable**: token counts, token cost, latency, throughput, CPU/RAM
usage — people WANT to see these (it's a transparency selling point, "know exactly what
your agents consume"). Scan for secret *shapes*, not English words: `sk-[A-Za-z0-9]{20,}`,
`-----BEGIN (RSA|EC|OPENSSH) PRIVATE KEY-----`, specific key prefixes, real
`PASSWORD=`/`API_KEY=` assignments with values. A bare grep for `token`/`secret`/`key`
false-positives on prose ("per-token bill", "the secret is...").

## Positioning rules (what actually gets a CEO to notice)

- **Lead with proof, not ranking.** "I run X, here's how" — never "I'm top-N". Brian once
  said "top 100 AI experts in the world" — the correct reframe is the specific claim with
  proof ("I run 8 agents on a $1,600 machine I built"), not the rank. A rank signals
  Dunning-Kruger; a specific claim with proof gets hired.
- **Use honest numbers.** Understating is as bad as overstating: "$500" (vs the real
  ~$1,600) made a real claim look exaggerated. Specific + verifiable beats round + vague.
- **Honest origin beats false lineage.** "Couldn't get X running, so I built my own" is
  stronger than "based on X" when you didn't actually build on it.
- **Code + writing together.** A docs-only repo reads as vaporware. Ship runnable code
  (schema + a working script), not just markdown.
- **One signature project done deeply beats ten half-finished repos.**
- **Lead with what it DOES, not what it IS** — "runs my network-marketing + affiliate +
  SEO businesses" lands harder than "a multi-agent system".

## Pitfall: UNIQUE key vs a dedupe feature

If a schema ships a dedupe/hygiene operation, the keyed column must NOT be `UNIQUE` —
otherwise duplicates can never exist and the dedupe is dead code. (Caught in the public
second-brain schema: `topic TEXT UNIQUE` contradicted the `--dedupe` hygiene operation;
removed UNIQUE so `--dedupe` has something to reconcile.) Verify a public script's
invariants actually hold before publishing — run the schema + the tool against a scratch
DB, not just `py_compile`.

## The public/private split (Brian's explicit boundary, Sep 2026)

PUBLIC — the recipe (open-source, get-found):
- `altair-senior-vp-agent` — the conversational Sr VP agent product.
- `successbrian-cms` — the content engine (multi-tenant, footer-credit flywheel).
- `successbrian-os` / `lyra` — the self-hosted OS + headless operator.

PRIVATE — the restaurant (never ship):
- `ContactFlowCRM` — network-marketing CRM, SOLD as SaaS (commercial → proprietary).
- `DealsDesk` — hardware deal-sourcing/grading/pricing alpha (not selling, still the edge).
- Brian's specific SEO tools — scoring weights, keyword data, AEO tricks.
- `altair-brain` — the actual SOUL/skills/scripts/radar (the real alpha).

Rule of thumb for the boundary: generalizable + repeatable → public (it's the advertisement);
specific + hard-won edge → private (it's the moat). Same line applies to content features:
ship the content-generation MACHINE (an agent turns a build-log into posts), never the
data/techniques/numbers. The named model fleet (Chuck/Penny/Morpheus/Shakespeare) is PUBLIC
recipe (memorable names = differentiator); the trained adapters and lead data stay private.
