# DealsDesk Architecture Fix — Dual-System Consolidation

## Problem

Two independent DealsDesk systems run in parallel. Both find eBay deals. Neither sends them to Brian. This is why Brian says "I'm not getting eBay offers."

**System 1 (24/7 Daemon — PRIMARY):** `/home/dealsdesk/dealsdesk_agent.py` — 798 findings/day → A2A to meghan-alpha only
**System 2 (Hermes Cron — SECONDARY/Legacy):** `~/.hermes/profiles/dealsdesk/` — 20 jobs, 52 scripts, most with `deliver: origin` + null origin = output goes nowhere

## Canonical Codebase

Confirmed by Brian (Jul 16, 2026): **`/home/dealsdesk/`** is the canonical DealsDesk code location. It's a git repo. Key files:

| File | Purpose |
|------|---------|
| `dealsdesk_agent.py` | 24/7 continuous agent (15-min cycles, hourly full scans) — runs as background daemon |
| `dealsdesk_cli.sh` | CLI wrapper: `dealsdesk chat`, `dealsdesk find`, `dealsdesk status`, `dealsdesk today` |
| `daily_sweep_report.py` | **Canonical daily sweep** — full bundle sweep, inventory audit, budget envelopes, builds check, auto-drop scan, price history refresh (reports to A2A meghan-alpha + writes memory/{date}.md). Symlinked as `~/.hermes/scripts/daily_sweep.py` for Hermes cron execution. |
| `daily_report.py` | Daily report via localhost:5050 API (also A2A) |
| `grading_engine.py` | Market value patterns, tier classification (psycopg2 → ecosystem_central) |
| `ebay_client.py` | eBay Browse API client |
| `cycle_improve.py` | Improvement cycle |
| `deal_api.py` | Flask API at localhost:5050 |
| `SOUL.md` | Agent identity doc |
| `AGENTS.md` | Agent startup docs |
| `research/` | Gemini research findings, hardware plans |
| `.git/` | Git history (10+ commits) |

**The `~/.hermes/profiles/dealsdesk/` dir (Hermes profile) has 52 scripts in `scripts/` that partially duplicate this logic. These are NOT the canonical source — they're the Hermes cron layer on top. The Hermes profile runs a gateway that hosts the cron scheduler, but the real work happens in the `/home/dealsdesk/` daemon.**

## The 24/7 Daemon (`dealsdesk_agent.py`) — Detailed State

**Status (Jul 16, 2026):** Running as PID 64557. Findings written to `/home/agents/workspace/findings/YYYY-MM-DD.md` — 798 eBay items found on Jul 16 alone across 30+ tracked search categories.

**Search categories (TRACKED list in code):**
- Priority 1 (🔴): NVMe pulls (Samsung PM9A3, SK hynix PE8010, Kioxia CD6-R) under $80, OptiPlex 5050 under $120, X99/X79 boards, dual LGA 2011-3 boards, DDR5 SODIMM under $120
- Priority 2 (🟡): EliteDesk 800 G3/G4, OptiPlex 7050, LGA 1150/1151/1200 boards, Precision T5810 boards, HP Z440/Z640 boards
- Priority 3 (🟢): AM4 boards, HP Z6 G4, Dell Precision T5810, RTX A2000 12GB

**Findings format:**
```
- 🟡 **OptiPlex 5050 SFF** — $26 (target: $120)
  _Dell OptiPlex 5050 SFF LGA 1151 DDR4 Motherboard 0FDY5C W/I5-7500 SR335 & 8GB_
  Source: eBay | Seller: tech-mart-sale | Condition: Used
  https://www.ebay.com/itm/146593324886
```

**Delivery:** Reports to meghan-alpha via A2A only. Does NOT send to Brian. This is the primary gap.

## The Hermes Cron System (Legacy/Secondary) — Detailed State

**Cron jobs:** 20 jobs in `~/.hermes/profiles/dealsdesk/cron/jobs.json`. See `references/cron-delivery-audit.md` for full inventory.

**Status patterns:**
- 10 jobs with `deliver: origin` + `origin: null` — output evaporates
- 7 jobs with `deliver: local` — output goes to gateway console only
- 1 broken job (script not found)
- 2 working: watchdog (no_agent script) and weekly (deliver: local)

**Key observation:** These 20 cron jobs consume LLM tokens (using poolside/laguna-m.1:free on Kilocode) for every cycle and produce nothing Brian sees. They find deals, grade them, report internally — then the output is discarded. This is wasted compute on top of the already-productive 24/7 daemon.

## Fix Approach Options

### Option A — Patch the 24/7 Daemon to Deliver to Brian Directly (Recommended)

Modify `/home/dealsdesk/dealsdesk_agent.py` to add Telegram delivery alongside its A2A reporting. This is the canonical codebase and the daemon produces the most findings.

Changes needed:
1. Add a `send_telegram(message)` function using Hermes `send_message` tool or direct Telegram bot API
2. In `report_findings()`, call Telegram send for top-tier deals after the A2A send
3. Add to `log_findings()` so written files also trigger a digest send

### Option B — Bridge cron job on altair profile

Create a single Hermes cron job on the **altair** profile (which IS connected to Brian via Telegram) that:
1. Reads `/home/agents/workspace/findings/YYYY-MM-DD.md` for today's findings
2. Parses the priority-1 (🔴) and priority-2 (🟡) tier items
3. Sends the top 5-10 to Brian via `deliver: origin` (which IS set on altair)
4. Runs every 6h so Brian gets fresh snipes

### Option C — Fix delivery on Hermes cron jobs

Patch all ~20 `dealsdesk` profile cron jobs to use `deliver: "telegram:1116052367"` instead of `deliver: origin`. This fixes System 2's output but still duplicates work with the daemon.

### Option D — Consolidation Path (Best Long Term)

1. Add Telegram delivery to the 24/7 daemon (Option A)
2. Pause or delete the redundant Hermes cron jobs in the dealsdesk profile (they duplicate work)
3. Keep only the watchdog (`dealsdesk-watchdog`, health monitor) if it provides unique value
4. If any cron-only scripts provide scouting the daemon doesn't, port that logic into the daemon

## Verification

After any fix, verify:
1. Brian sees eBay snipe offers on Telegram within the next cycle
2. Check `cron/jobs.json` for `last_delivery_error: null` on retained jobs
3. Check `/home/agents/workspace/findings/` for continued new findings
4. Confirm the daemon is still running (`pgrep -f dealsdesk_agent.py`)

## How to Talk to DealsDesk Agent

The DealsDesk 24/7 daemon:
- **A2A hub status:** Expected to be "active" but as of Jul 16 shows "offline" — A2A messages are queued but not guaranteed to be picked up
- **Filesystem channel:** Write to `/home/agents/workspace/inbox/` — the agent polls this directory
- **Logs:** Daemon output goes to socket (not a stable log file). Finding files are the best evidence of activity
- **Reliable communication:** The most reliable way to coordinate with DealsDesk is to write directives to the findings directory or to patch the code directly (same machine, same filesystem)
