---
name: sunday-briefing-system
description: Use when running or debugging the Sunday briefing system.
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Sunday Briefing System

Brian's Sunday morning briefing is a two-part system: a **generator** that creates the briefing .md file, and a **conductor** that walks Brian through it topic by topic.

## Architecture

### Part 1 — Generator (`/home/successbrian/bin/altair_briefing.py`)

Runs as a cron job (every Sunday morning). Collects live state (disk, cron jobs, second_brain entries, question_engine, knowledge_bridge), loads context files from `~/.hermes/profiles/altair/briefings/context/`, then calls an LLM to generate 5-15 briefing topics. Writes the result to:

```
~/.hermes/profiles/altair/briefings/<YYYY-MM-DD>-<slot>.md
```

**LLM routing** (critical — this changes):
- Originally: DeepSeek-150B via HTTP (Colibri API at `http://127.0.0.1:7878/v1/chat/completions`)
- **As of Oct 4 2026: DeepSeek-150B removed from k11-alpha. Replaced with Qwen3.6-35B-A3B local model.**
- The generator must be rewired to use the local model endpoint, not DeepSeek.

**State gathering**: `routine.py` helpers in `common.py` — `pg_rows()` for SQL, `sb_log()` for second-brain writes.

### Part 2 — Conductor (`~/bin/altair_routines/routine.py briefing`)

Walks the generated .md through topics one at a time. **Does NOT generate content** — it only reads existing files.

Commands:
```bash
routine.py briefing start --date YYYY-MM-DD --slot sunday   # load first topic
routine.py briefing next --session brief-YYYY-MM-DD-sunday --feedback "Brian's reply"  # advance
routine.py briefing status --session brief-YYYY-MM-DD-sunday  # check progress
```

State stored in `~/bin/altair_routines/state.db` (SQLite): `sessions` + `briefing_topics` tables.

**Pitfall**: If you run `start` and the .md doesn't exist, it fails with "Say so plainly; never fabricate." The conductor has NO generation capability.

## File layout

```
~/.hermes/profiles/altair/briefings/
├── <date>-<slot>.md          ← generated briefing (one per run)
├── cron.log                  ← generator cron output (keep for debugging)
└── context/                  ← reference material loaded by generator
    ├── blog-network.md
    ├── ecosystem-changelog.md
    └── pending-decisions.md

~/bin/altair_routines/
├── routine.py                ← conductor entry point
├── briefing.py               ← conductor logic (parse, state machine)
├── common.py                 ← shared helpers (SQL, state.db, second-brain log)
└── state.db                  ← conductor session state (SQLite)

/home/successbrian/bin/altair_briefing.py  ← generator (needs rewiring after DeepSeek removal)
```

## Troubleshooting

See `references/briefing-troubleshooting.md` for common failures and fixes.

## Pitfalls

- **Generator ≠ Conductor**: The generator makes the file; the conductor walks it. If `routine.py briefing start` says no file exists, the generator hasn't run or failed — the conductor can't fix that.
- **LLM availability**: Generator calls an LLM to produce topics. If that model is down/unavailable, generation fails. Check model endpoint before running generator.
- **State.db survives runs**: Re-running `start` for the same date+slot reuses the existing session. To reset, clear the session from state.db.
- **Context files are static**: They live in `briefings/context/` and are loaded verbatim by the generator. Update them when the ecosystem changes.
