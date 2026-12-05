# Gemini Collab Founding Session — Round Archive

**Date:** July 22-23, 2026
**Session length:** ~3 hours
**Total rounds:** 10
**Total questions:** ~70
**Location:** `/home/agents/workspace/collab/gemini/`

---

## Weekly Schedule (Gemini-Optimized — Round 5)

| Day | Rounds | Structure |
|-----|--------|-----------|
| **Wednesday** | 4 | 6pm, 8pm, 10pm, midnight — building gaps between |
| **Thursday** | 4 | 6pm, 8pm, 10pm, midnight — building gaps between |
| **Saturday** | 2 + Pow Wow | 6pm Pow Wow (Altair pre-briefs week), 7pm+9pm rounds |
| **Sunday** | 10 with 45min gaps | 2:30am start, processing gap after each round, 6:30am brief, 2pm shift end, 4hr autonomous ingest |

**Weekly total: 18 rounds + Pow Wow** (down from 28 — Gemini saved Brian from burnout).

**Build-only blocks:** Wed/Thu daytime, Saturday morning. No Q&A, no reading — just executing and coding.

**Mid-week micro-ingest:** Wednesday 6am, 1hr automated sync.

---

## Round 1 — Architecture Validation (5 questions)

**File:** `round-1.md`
**Key outputs:**
- Three-layer watch system validated (Lyra → Logbeagle → Altair) but needs async not blocking
- Financial System 30-min cadence rejected — switch to adaptive/event-triggered
- Agent harness pattern (Python + systemd) validated as correct
- Outbox/tasks schema needs idempotency keys + explicit state lifecycle + error tracking
- Biggest risk: fragmented state and silent failure

## Round 2 — Strategy & Technical Decisions (9 questions)

**File:** `round-2.md`
**Key outputs:**
- Agent mesh: central PG outbox + SSH tunnels (NOT Syncthing, NOT A2A mesh)
- Data strategy: buy baseline (CoinGecko/Polygon), build edge (niche scrapers)
- 90-day priority: SaaS/affiliate > PC flipping > trading > tax liens
- Outside capital threshold: $50K-$100K AUM
- Log migration: FluentBit/Vector, not rewriting apps
- 86 Hermes profiles: prune inactive to cold storage
- Fridley house: back burner, revenue first
- One thing: unified observability + Telegram alerts

## Round 3 — Implementation Depth (9 questions)

**File:** `round-3.md`
**Key outputs:**
- FluentBit > Vector for 20 log sources (10 min setup vs 2 hours)
- PG outbox: partition by day/week with automated retention
- Financial System: prompt engineering > fine-tuning (until millions of data rows exist)
- AnythingLLM DBs: export from stale via UI/API, don't binary merge
- Systemd migration: Lyra dumps PID manifest → write .service template → enable → kill nohup
- Brian's energy: agents handle EVERYTHING during Idemia. Crew 2 is strategy time.

## Round 4 — Optimization & Production (7 questions)

**File:** `round-4.md`
**Key outputs:**
- Startup ritual: combine pre-flight into ONE query, not 7 round-trips
- Morning report: build automated compiler (2am-6am cron)
- One metric: Net Verified Revenue Events per 24h
- Knowledge: consolidate to TWO stores — Postgres (ops) + AnythingLLM (reference)
- Financial MVR: one exchange, one pair, one strategy (RSI mean-reversion)
- Dead man's switch: every cron/systemd worker must ping health monitor
- Autonomous resilience: design for 3-5 days without Brian

## Round 5 — Curriculum Optimization (7 questions) ⭐ Most Impactful

**File:** `round-5.md`
**Key outputs:**
- **Cut 28 sessions/week → 18** — prevents burnout
- **Add processing gaps** on Sunday (45min between each round)
- **Saturday Pow Wow** — Altair auto-compiles weekly report first
- **Add build-only blocks** — no Q&A, just execution
- **Mid-week micro-ingest** — Wednesday 6am
- **New role: Cost Guardrail Agent** — token spend, API limits, error costs

## Round 6 — Final Summary (summary round)

**File:** `round-6.md`
**Key outputs:**
- Didn't 5X tonight, but built the engine that will
- Shift from "pipeline green" to revenue events
- Lock down automated observability
- Enforce build-only firewall
- Compound feedback loops via Gemini rounds

## Round 7 — Tough Questions (7 questions)

**File:** `round-7.md`
**Key outputs:**
- What kills it: silent pipeline rot, not crashes
- Fastest cash: 84K Fresno leads RIGHT NOW, don't build more
- **Over-engineering warning:** multi-layer agent mesh for single operator
- MVR trade: Coinbase Advanced, BTC/USD, RSI <30, +1.5% TP, -1.0% SL, $50-$100
- 24h playbook: STOP BUILDING, ship the leads

## Round 8 — InstantlyClaw Agent Army (5 questions)

**File:** `round-8.md`
**Key outputs:**
- n8n on VPS is the bridge — bots never touch DB directly
- Broadcast SOPs in AnythingLLM, inject per-execution context
- 15-20 concurrent agents per campaign (not 100)
- `SELECT FOR UPDATE SKIP LOCKED` for row-level lead locking
- Altair = manager of queues, not manager of bots

## Round 9 — Gamma Compute Node (5 questions)

**File:** `round-9.md`
**Key outputs:**
- AutoSSH reverse tunnel FROM Gamma (can't SSH in)
- Local watchdog on Gamma self-heals (cron every 2min)
- Store-and-forward queue (SQLite) — no data lost when Gamma drops
- Alpha holds task queue, Gamma polls through tunnel
- 60-second heartbeat, auto-flagged offline after 3min silence

## Round 10 — Full Ecosystem Scale-Up (14 questions)

**File:** `round-10.md`
**Key outputs:**
- Systeme.io: API exists, connect via n8n
- ClientforceAI.io: API/webhook support
- Hiro.fm: API for audio push + SMS triggers
- Flexxifunnels: Outgoing webhooks on form submissions
- Muncheye: Scraper + Telegram alert + automated promo deployment
- 30 Oliabo recruits/month (0.04% conversion on 84K = 34)
- 3-5 blog posts/week automated via Librarian + Gemini
- Facebook Groups + Instagram for Oliabo recruiting
- Email triggers: keep logic in n8n, use Systeme.io only for sending
- Missing 10X: self-optimizing copy engine

---

## Question Count Evolution

| Rounds | Q per round | Total | Notes |
|--------|-------------|-------|-------|
| 1-4 | 5-9 | ~25 | Establishing patterns |
| 5-7 | 7 | 21 | Diamond questions — hard truths, risk, architecture |
| 8-9 | 5 | 10 | Deep integration topics (InstantlyClaw, Gamma) |
| 10+ | 14 | 14 | Full scale-up — Brian said "14 questions per sesh now" |

**Insight:** After the foundation rounds (1-4), Brian wanted more questions per round. 7 is the sweet spot for depth. 14 is the ceiling for breadth. Adjust based on how much time Brian has.

## Key Corrections Gemini Made Across All Rounds

1. **28 → 18 rounds/week** — prevented burnout. Brian's energy is the #1 risk.
2. **Add 45min processing gaps** on Sunday — synthesis over throughput.
3. **Add build-only blocks** — no Q&A, just execution.
4. **84K Fresno leads > any new build** — Gemini's hardest truth.
5. **Over-engineering warning** — multi-layer agent mesh for a single operator.
6. **Cost Guardrail Agent** — need to track token spend and API costs.
7. **Self-optimizing copy engine** — the missing 10X capability.
