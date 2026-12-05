# Free AI Model / Free-Credit Offer Early Detection

Domain instance of the intelligence-scouting pattern. Goal: detect when an AI
inference-cloud provider (GMI Cloud, Together, Fireworks, Groq, OpenRouter,
Cerebras, DeepInfra, Novita, Hyperbolic, RunPod, Modal) launches a "free model"
or "free API credits" promo, as EARLY as possible — before/without paying any
per-provider deposit.

## Keystone signal (verified Aug 26 2026)

OpenRouter's public models endpoint — NO auth, free:

    curl -s https://openrouter.ai/api/v1/models

Returns ~417 models. Free routes carry a `:free` suffix on the id AND $0 pricing
(`pricing.prompt == "0"` and `pricing.completion == "0"`), ~21 free models at any
time. Example free ids seen live: `minimax/minimax-m3:free`,
`minimax/minimax-m2.7:free`, `nvidia/nemotron-3.5-lightning:free`,
`z-ai/glm-5.2:free`, `openrouter/free`.

A cron that diffs this endpoint for NEW `:free` / $0 routes catches nearly every
free-model offer 15-60 min after it goes live, because OpenRouter is where every
inference provider's free tier surfaces first — no per-provider scraping needed.

Key implication: a provider's "free X for N days" (e.g. GMI Cloud's MiniMax Week,
Aug 24 - Sep 6 2026) is usually ALSO served as `:free` on OpenRouter, which
sidesteps the provider's prepaid-deposit gate.

## Speed ladder (where offers surface first)

- 0-15 min: X/Twitter (founder/DevRel posts) + Discord #announcements
- 15-60 min: OpenRouter directory + Hacker News
- 1-4h: r/LocalLLaMA / r/LocalLLM
- 12-24h: GitHub "free-for-dev" repo + aggregators
- 24-48h: newsletters (TLDR AI, Ben's Bites, Unwind AI)

Pre-announcement signal (before the promo page even exists): Hugging Face model
uploads + GitHub SDK/staging-doc changes. Watch
`https://huggingface.co/api/models?sort=createdAt&direction=-1`.

## Scout blueprint (deterministic, no agent autonomy)

1. OpenRouter /api/v1/models → diff for new `:free` / $0 routes (keystone)
2. Hugging Face /api/models?sort=createdAt → diff newest weight uploads
3. r/LocalLLaMA + r/LocalLLM `new.json` → keyword filter
4. Provider blog RSS: gmicloud.ai, together.ai, fireworks.ai, groq.com,
   cerebras.ai, deepinfra.com, novita.ai, hyperbolic.xyz, runpod.io, modal.com
5. GitHub "free-for-dev" repo (12-24h catch-all)

Keyword filter: free, $0, trial, credits, free tier, free for, deposit, promo,
giveaway, "14 days", "N days".

Alert threshold: any NEW `:free` route, or any source hitting ≥2 keywords → push
CRITICAL to knowledge_bridge / Telegram.

## Creator / community watchlist (SPOT-CHECK handles before wiring)

- X: @_akhaliq (Ahsen Khaliq — every HF drop in minutes), @bartowski (GGUF
  quants), @openrouterai, @bindureddy, @rohanpaul_ai, @swyx, @simonw
- YouTube: Matthew Berman, Fahd Mirza, WorldofAI, Cole Medin, Matt Wolfe (Fri roundup)
- Discord: OpenRouter #announcements, Hugging Face, Groq, Together AI
- Newsletters: TLDR AI (daily), Ben's Bites (daily), Unwind AI (3x/wk),
  Latent Space, Interconnects

NOTE: Gemini gave inconsistent X handles for the same person across runs
(@AK92501 vs @_akhaliq; @OpenRouterAI vs @openrouterai). Verify handles before relying.

## Gotcha: "free" ≠ free access

Inference clouds are prepaid. "Free model for N days" = token pricing waived, but
the platform may still require an initial deposit (GMI Cloud: $50, +$3 bonus)
before it serves ANY request. The official FAQ says "account is free" but does not
waive the balance gate. Always check for a deposit/top-up requirement before
assuming a "free" model is actually usable.

## Announcement channels (for the providers themselves)

- Fast (0-2h): X/Twitter + Discord + Reddit. Slow (2-24h): blog/newsroom (canonical),
  email newsletter, LinkedIn.
- Blog paths: gmicloud.ai/blog, together.ai/blog, fireworks.ai/blog,
  groq.com/newsroom, openrouter.ai/blog + /changelog, cerebras.ai/blog,
  deepinfra.com/blog, novita.ai/blog, hyperbolic.xyz/blog, blog.runpod.io, modal.com/blog
