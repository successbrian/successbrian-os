# Auto-Huddle v2 Reference — Multi-Mode Architecture

## Script
`/home/successbrian/scripts/auto_huddle.py` — 477-line Python script.

## 4 Modes

| Mode | Cron Slots | Rounds | Voting | Topics |
|------|-----------|--------|--------|--------|
| `night-strategic` 🌙 | Mon 23:30, Tue 23:30 | 5 | R4 | Ecosystem diagnostic, revenue deep-dive, bottleneck analysis, priority pitch, commitments |
| `post-shift-exec` 🔧 | Thu 2:15, Fri 2:15 | 3 | R2 | Shift debrief, triage & prioritize, action assignment |
| `weekly-council` 🏛️ | Sat 7:30 | 6 | R4 | Week in review, hardest problems, opportunity pitch, council vote, resource allocation, commitments & training |
| `morning-briefing` ☀️ | Mon/Tue/Thu/Fri 8:30 | 2 | None | Overnight digest, today's priorities |

## Key Functions

- `detect_mode()` — infers mode from time/day; cron passes `--mode` flag
- `get_active_vps()` — SQLite `huddle_vps WHERE active=1`
- `get_ecosystem_context()` — PostgreSQL: agent_dreams + knowledge_bridge
- `get_agent_needs()` — PostgreSQL: altair.agent_needs (falls back to "none")
- `call_deepseek()` — urllib to DeepSeek API with VP persona as system prompt
- `run_vp_response()` — role-plays one VP's response to a topic
- `run_altair_synthesis()` — Altair synthesizes all VP responses
- `run_voting_round()` — Altair proposes 3-5 priorities, each VP votes via DeepSeek, Altair tallies
- `deliver_to_brian()` — LPUSH to Redis `altair:outbox` for Telegram bridge
- `compile_digest()` — builds phone-readable digest with per-round summaries

## VP Personas (9)

Each persona dict: `name`, `role`, `personality`, `expertise`, `prompt_prefix`.

VPs: dealsdesk, lyra, mavity, enrichment-specialist, gotbackup, onetrade, real-estate-lead, monetization-specialist, vera.

## Cron Setup

System crontab entries at:
```
30 23 * * 1 --mode night-strategic
30 23 * * 2 --mode night-strategic
15 2 * * 4  --mode post-shift-exec
15 2 * * 5  --mode post-shift-exec
30 7 * * 6  --mode weekly-council
30 8 * * 1  --mode morning-briefing
30 8 * * 2  --mode morning-briefing
30 8 * * 4  --mode morning-briefing
30 8 * * 5  --mode morning-briefing
```

## Replaces Saturday AI Summit

The Saturday 7:30 AM `weekly-council` mode replaces the failed Saturday AI Summit (deprecated Aug 7, 2026 per Brian). The summit's multi-phase cron pipeline never worked reliably.

## Verification

`/tmp/hermes-verify-v2.py` — 17/17 checks passed Aug 7, 2026: API key, VPs, personas, DB lifecycle, DeepSeek API, PG context, voting engine, digest compilation, Redis delivery.
