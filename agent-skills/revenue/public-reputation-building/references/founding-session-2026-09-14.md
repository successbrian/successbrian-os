# Founding session — 2026-09-14

## GitHub repo layout (public recipe / private alpha split)

| Repo | Visibility | Contents |
|------|-----------|----------|
| `successbrian/successbrian-os` | PUBLIC | SBOS story + architecture + generic code (schema.sql, knowledge_hygiene.py) |
| `successbrian/altair-senior-vp-agent` | PUBLIC | Clean Hermes fork (6 Altair modifications) + portfolio README |
| `successbrian/altair-brain` | PRIVATE | SOUL.md, skills, scripts (incl. liquidation_radar.py — the alpha) |

Live data (dealsdesk.liquidation_signals, detector recipe, second brain) stays in the
DB on K11-Alpha — never in any repo.

## Strategy doc
`/home/successbrian/GITHUB-VISIBILITY-STRATEGY.md` — the full 90-day plan, metrics, rules.

## SBOS wiring (initiative-goal graph)
- **Initiative 32** "Public Visibility & Reputation" (active, critical) — goals 1780-1785 + 1789:
  1780 Daily Content Production, 1781 GitHub Coding Daily, 1782 Second Brain for Agents Repo,
  1783 Hero AI Demo Tool, 1784 $1,600 Machine Long-Form, 1785 Blogging Cadence,
  1789 AI YouTube Influencer Visibility.
- **Initiative 33** "Model QLoRA Training" (active, critical) — goals 1786 Chuck Lead-Tagging,
  1787 Penny Extraction, 1788 Morpheus Analysis. Plans in `altair.qlora_training_plans` (7 rows).

## Daily automation (cron)
- `daily-content-production` 9am — writes one content draft (thesis topics).
- `daily-github-coding` 2pm — commits/pushes to a public repo.
- `agentic-watch-weekly` Sunday 10am — reviews Hermes upstream + industry harnesses.

## Hardware truth (for the story)
K11-Alpha (GMKtec K11): $497 barebones + $399 2TB Gen4 NVMe + $699 96GB DDR5 SODIMM = **$1,595
(~$1,600)**, RAM now worth more than paid. Story says "~$1,600 self-assembled machine" — NOT "$500".

## Model fleet (for training plans)
- **Chuck** = MiniCPM5-2B (lead tagging, CPU/RAM, 98% tiering rule).
- **Penny** = Qwen 2.5 7B (extraction — zero-hallucination, exact-quote validated).
- **Morpheus** = Qwen 2.5 14B (analysis — 6 existing adapters + deal/lead quality scoring).

## Key decisions
- Gemini Pro has NO ecosystem visibility — take its strategy, verify its facts against live.
- Never ElevenLabs for TTS. Voice clone = CloneVoices.ai (290 min / 50 req per day caps).
- Selective patching only — never blind `hermes update`.
