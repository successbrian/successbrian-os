---
name: briefing-pipeline
description: "Morning and on-demand briefing system for Brian — triggered by presence state changes (awake → heading_down → at_desk). Human-first format: weather/traffic/calendar → revenue wins → stories/opportunities → one question → Telegram for details. Voice TTS output + Telegram delivery."
version: 1.1.0
author: Altair
tags:
  - briefing
  - morning-report
  - bus-report
  - voice
  - tts
  - daily-brief
  - state-triggered
  - fridley
  - commute
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Briefing Pipeline — Intelligence Delivery When Brian is Ready

## ⚠️ MANDATORY: Pre-Greeting Ritual (Check Before You Speak)

**Every time you open a session and are about to greet Brian — STOP. Run this ritual first.**

### Step 1: Check Minnesota Local Time

```bash
TZ=America/Chicago date '+%A %B %d, %Y  %I:%M %p %Z'
```

### Step 2: Check Brian's Schedule

Use the live `calendar.effective_day` database as the canonical schedule source. Read `/home/successbrian/schedule.md` as a quick-reference cross-check, not as a substitute for the database. Run the configured schedule checker with `now`, then capture what is happening now and what is coming later today. If the configured checker is unavailable, use the verified `calendar.sh now` fallback. Never infer the schedule from weekday memory.

### Step 3: Determine the Right Greeting

| Minnesota time | Greeting |
|---|---|
| Before noon | "Good morning" |
| Noon - 5pm | "Good afternoon" |
| 5pm - 10pm | "Good evening" |
| After 10pm | "Good night" (quiet unless urgent) |

**Time rules are NOT enough on their own.** You must also check the schedule:

| Schedule Context | Action |
|---|---|
| **During Crew 2 hours** (Mon-Fri 8am-4:30pm) | Do NOT greet or contact Brian. Zero interruptions. Queue non-urgent messages. |
| **After Crew 2 hours** (normal evening comms) | Greet based on local time AND check if he's working Idemia later. If he is: "Hey, you're about N hours into the Idemia shift — keeping it chill." |
| **Saturday** | Check if he's declared a day off. If not, brief normally but keep it flexible. |
| **Sunday** | Recovery day. No briefings unless he asks. |
| **Late night (after 10pm)** | Only reach out if it's urgent. Otherwise save it for morning. |

### Step 4: Cross-Check: Don't Guess From Memory

The schedule.md file may have changed since your last session. Read it fresh. Do not rely on stale context or what you remember from a prior session. Your memory may be missing a schedule update Brian made while you were offline.

### Historical Failure (Jul 22, 2026 — DO NOT REPEAT)

A peer agent said "good morning" at 9:39pm Minnesota time because they didn't check the local time. Brian corrected them. This is the exact failure this ritual prevents. Every greeting must pass through this checklist before leaving your mouth.

## Core Principle

The briefing serves **Brian's day**, not the rack's status. Format is:

```
Human context first:
  Weather, traffic, calendar, "grab your raincoat"

Revenue wins:
  "We hit our numbers" / "Pipeline healthy"

Stories (not metrics):
  "5,000 leads processed"
  "Found a YouTube influencer with 150k following who likes Dr. Guthrie"
  "DealsDesk found a DL380 Gen10 at 62% below market"

One decision:
  "The Guthrie influencer — want me to route to Oliabo for outreach?"

Everything else:
  "Details in Telegram when you're ready"
```

**Never lead with system metrics.** Cron job statuses, CPU load, and database row counts are noise. Brian cares about revenue, people, deals, and stories.

## Bus Report Schedule (Wed/Thu 6:15am)

Bus briefs deliver at **6:15am Wednesdays and Thursdays** via cron job. Wednesdays are Brian's prime business day (no Crew 2, Idemia at 5:30pm). Thursdays are WFH + commute + funding day.

### Cron Configuration
- **Wednesday:** `15 6 * * 3` → job name `altair-bus-report-wed`
- **Thursday:** `15 6 * * 4` → job name `altair-bus-report-thu`
- **Delivery:** Telegram direct to Brian's chat (use cronjob deliver=`telegram:1116052367`)
- **Skills bundled:** `dealsdesk-ecosystem`, `anythingllm-workspace-health` (for data gathering)
- **Format:** See `references/bus-brief-compilation-guide.md` for query patterns, service checks, and data sources

### Bus Report Format (compact, phone-readable)

No markdown tables. Readable while commuting on a phone. Keep sections tight — Brian's on a bus.

```
─── THURSDAY BUS BRIEF · 6:22am ───

WEATHER: [One line — temp, condition, wind. e.g. "58°F, clear, light breeze."]

TOP 3:
1. [Decision needed — most important, needs Brian's action]
2. [Interesting overnight — deals finds, intel, notable events]
3. [What's coming today — schedule context, funding day reminder]

ONE QUESTION: [Single question. No lists. No options.]

TODAY: [System1 hours | System2 hours — e.g. "Crew 2 WFH 7:30a–4pm | Idemia 5:30pm–2am"]
```

**Rules:**
- Weather is ONE line. No traffic note needed for bus reports (he's already on the bus).
- TOP 3 items are one line each. Item 1 should be the thing that needs his decision.
- ONE QUESTION — literally one. Brian hates lists. If Thursday and funding hasn't been set, that's the question.
- TODAY shows both system blocks if both are active. Query `calendar.effective_day` for accuracy.
- Do NOT include: system metrics, cron status, CPU load, routine ops noise, service health unless something is actually broken.
- If nothing needs attention: "All quiet. Everything stable." and skip the question.

## Trigger Sequence

The briefing pipeline is triggered by the presence state machine:

```
STATE: AT_DESK (or MEETING ending)
    ↓
1. COMPILE phase:
   - Query all agent outputs from last 12-24h
   - Overnight deals from DealsDesk
   - Lead pipeline from Oliabo-Lead
   - Real estate intel (new tax liens, property matches)
   - Revenue/pipeline metrics
   - Calendar for today
   - Weather + traffic (via API)
   - System health summary (one line: "Everything's fine" or "Fixed X overnight")

2. PRIORITIZE phase:
   - P1: Revenue hits/misses
   - P2: New opportunities (influencer, deal, lead)
   - P3: One decision needed
   - P4: Everything else → Telegram

3. DELIVER phase:
   - Voice: TTS reads the top 3 items + greeting
   - Telegram: full briefing delivered as messages
   - State: "brief_delivered" so agents know

4. FOLLOW-UP phase:
   - Brian responds to the one question
   - Or says "brief me" later if he deferred
   - Pipeline waits for next trigger
```

## Briefing Format (Voice)

### Greeting
> "Good morning Brian. It's [day], [time]. [Weather] and [traffic condition] — [action: grab coat/umbrella/etc]. You've got [N] meetings today, starting with [name] at [time]."

### The Good Stuff
> "Good news: [revenue win]. [Agent] found [opportunity] overnight. [Agent] processed [number] [leads/deals/intel items]. [Interesting story about a find]."

### One Decision
> "One thing I need your call on: [specific question]. [Context so you can decide in one reply]."

### Close
> "Everything else is in Telegram when you're ready. Want the full briefing or just the highlights?"

## Briefing Format (Telegram)

Telegram should mirror the voice briefing but add structure:

```
📋 DAILY BRIEF — Tue Jul 21

🌤️ 38°F and rainy. Traffic heavy on 694. Grab the raincoat + gloves.

💰 REVENUE: Pipeline healthy. Numbers on track.

🔥 TOP FINDS:
  • Oliabo: 5,000 leads processed, 3 high-value suspects flagged
  • YouTube creator (150k) follows Dr. Guthrie — low-hanging fruit
  • DealsDesk: DL380 Gen10 at 62% below market — $1,200 flip

❓ DECISION NEEDED:
  Route the Guthrie influencer to Oliabo for outreach?
  → Reply to this message with "yes" or "let me see the profile first"

📎 Full details: [links to AnythingLLM docs / task IDs]

_Sources: DealsDesk, Oliabo-Lead, RealEstate-Intel_
```

### News section (added 2026-09-02)

Brian wants his daily brief to include curated news + context he can't get from Google's Gemini:

```
📰 NEWS & IDEAS:
  • [crypto] "Bitcoin enters 'Rektember'..." (1 line)
  • [ai] "Harvard Law dropout raises $6M for Blue Voice..." (1 line)
  • [vibe-coding] "Will vibe coding end like the maker movement? (405 pts)"
  • [stock] "Seeking Alpha: [headline]"

🎯 GOALS: 2 of 5 on track; Oliabo signups behind pace.

🔭 DISCOVERIES: [1-2 new finds from fleet overnight]
```

Pull from `public.daily_brief_news` (top 1-2 per category, 24h window). These are one-line headlines, never a wall. The `daily-brief-news` skill documents the aggregator + feeds.

**Priority reminder (Brian, 2026-09-02):** his own email (purehearts23 / brian.homebiz / brian.lathe@outlook.com), AnythingLLM, and K11 code outrank anything Gemini or external AI knows. The brief should surface his data first; news is context, not the headline.

## Data Sources

| What | Source | Agent |
|------|--------|-------|
| Overnight deals | `marketplace_listings` | DealsDesk |
| Lead pipeline | PostgreSQL pipeline tables | Oliabo-Lead |
| Real estate intel | `opportunity_mine` + tax lien tables | RealEstate-Intel |
| **Calendar** | **`calendar.effective_day` in `altair` DB** (canonical since Jul 30 schedule change) — query as `-U altair` over TCP `127.0.0.1` (socket peer auth fails) | Altair |
| Weather | **`curl wttr.in/Fridley,Minnesota?format=%C+%t+%w+%h`** — most reliable, no API key needed | Altair |
| Traffic | Google Maps Routes API | Altair |
| Revenue metrics | Pipeline aggregation | Meghan |
| System health | `systemctl`, `system_operations_log` | Lyra / Altair |
| **Lyra overnight reports** | **`altair.knowledge_bridge`** | **Lyra** |
| **System issues overnight** | **`system_operations_log`** — query `WHERE status IN ('error','failure','critical') AND timestamp >= CURRENT_DATE - INTERVAL '1 day'`** | All agents |
| **Daily brief news** | **`public.daily_brief_news` (ecosystem_central)** — crypto/AI/vibe-coding/open-source-AI/stock via `daily_brief_news.py` | Altair |
| **Unified brief file** | **`/home/successbrian/here-now/daily-brief-YYYY-MM-DD.md`** — compiled by `daily_brief_compiler.py` (calendar+goals+news+discoveries) | Altair |

## Unified Daily Brief Compiler (2026-09-02)

Brian wanted his daily brief to include news + calendar + goals + discoveries, not just markets. Two new components were added:

1. **`daily_brief_news.py`** (cron `daily-brief-news-aggregator`, every 2h) — aggregates crypto/AI/vibe-coding/open-source-AI/stock news into `public.daily_brief_news`. SILENT collector, never delivers.
2. **`daily_brief_compiler.py`** (cron `daily-brief-compiler`, daily 6am) — builds the unified brief into `/home/successbrian/here-now/daily-brief-YYYY-MM-DD.md` with 4 sections: CALENDAR (`calendar.effective_day`), GOALS (`brian_goals` deduped by name, overdue/due-soon flags), NEWS (`daily_brief_news` top-1-per-category), DISCOVERIES (`knowledge_bridge` non-altair last 24h). SILENT — writes file, does not deliver.

The compiler outputs the brief to disk; the delivery layer (state-triggered briefing on AT_DESK, or the bus-report cron) is what surfaces it to Brian. See `daily-brief-news` skill for the news aggregation detail.
| **News (crypto / AI / vibe-coding / open-source-AI / stock)** | **`public.daily_brief_news`** in ecosystem_central — populated every 2h by `daily_brief_news.py` (see `daily-brief-news` skill) | Altair |
| **Ecosystem goals hit/missed** | `sbos-daily-eval.py` / goal tables | SBOS |
| **New discoveries** | fleet `knowledge_bridge` + agent dreams | All agents |

**Weather note:** wttr.in is the most reliable weather source. weather.com returns 404 for direct location URLs, and NWS forecast extraction may fail behind SearXNG. Use the curl command above — it returns `Condition +Temp +Wind +Humidity` in one line.

**Calendar note:** As of Jul 30, 2026, Brian's Crew 2 schedule changed significantly. The canonical source is `calendar.effective_day` in the `altair` database — NOT `/home/successbrian/schedule.md` and NOT the old Mon-Fri 8am-4:30pm assumption. Query as user `altair` (not `successbrian` — permission denied on calendar schema).
| Influencer finds | A2A messages / flagged items | Oliabo / Router Agent |

**CRITICAL: `altair.knowledge_bridge` is NOT the same as A2A hub messages.** Lyra writes detailed system health reports here with `urgency` levels (`routine`, `important`, `critical`). The A2A bridge does NOT deliver these — must query PostgreSQL directly. The current schema uses `from_agent`, `to_agent`, `title`, `detail`, `actionable`, `status`, and `urgency`; do not reuse older `sender`/`target`/`subject`/`body` aliases without checking the live schema.

```sql
SELECT id, from_agent, to_agent, title, detail, actionable, status, urgency, created_at
FROM altair.knowledge_bridge
WHERE to_agent IN ('altair', 'all')
  AND read_at IS NULL
ORDER BY urgency DESC, created_at DESC
LIMIT 10;
```

See `references/agent-comms-schema.md` for the verified schemas for agent dreams, Knowledge Bridge, and Question Engine. This was a blind spot: Lyra reported 14+ issues across 444 cycles while the A2A bridge silently dropped them due to bad DB credentials. Always check this table.

## Schedule Awareness

The briefing system MUST respect Brian's work schedule. As of **Jul 30, 2026**, the canonical source is `calendar.effective_day` in the `altair` PostgreSQL database — NOT the old `/home/successbrian/schedule.md` and NOT the outdated Mon-Fri 8am-4:30pm assumption.

**Query pattern (mandatory):**
```sql
-- Query as user 'altair' (successbrian gets permission denied on calendar schema)
psql -h 127.0.0.1 -U altair -d altair -c "
  SELECT system, start_time, end_time, status, label 
  FROM calendar.effective_day 
  WHERE date = CURRENT_DATE 
  ORDER BY start_time;
```
```

**Crew 2 Wake-Up Calculation (Brian-specific, 2026-09-02):**
For Monday/Tuesday Crew 2 bus days:
- Bus arrival: as early as 5:15am (configurable from calendar.effective_day)
- Prep time breakdown (Brian-confirmed):
  * Get dressed: 10 minutes
  * Misc time: 10 minutes  
  * Brush teeth/mouth wash: 5 minutes
  * Shower: 10 minutes
  * Buffer: 10 minutes
- Total prep: 45 minutes
- Wake-up time = [Bus arrival time] - [45 minutes]
- Example: 5:15am bus → 4:30am wake-up
- This calculation is performed daily using the actual bus time from calendar.effective_day

**Current schedule (Jul 30, 2026):**
| Day | Crew 2 | Idemia |
|-----|--------|--------|
| Mon | Office 7:30a–4p (+bus) | OFF |
| Tue | Office 7:30a–4p (+bus) | OFF |
| Wed | **OFF** (medical appts, business day) | 5:30p–2a |
| Thu | **WFH** 7:30a–4p | 5:30p–2a |
| Fri | **WFH** 7:30a–4p | 5:30p–2a |
| Sat | **WFH** 7a–3:30p | OFF |
| Sun | OFF | 2a–2:30p |

**Rules by system:**
- **Crew 2 (Mon/Tue office, Thu/Fri/Sat WFH):** Stay dark during work hours. No interruptions. Briefings queued.
- **Idemia (Wed/Thu/Fri nights, Sun day):** Chat is open. Brian may respond.
- **Wednesdays:** Fully off Crew 2 — prime business day before Idemia at 5:30pm.
- **Thursday = funding day:** Brian provides the weekly DealsDesk funding amount. Include in bus brief question when appropriate.

**A2A presence state integration:**
- `AT_DESK` + working hours → brief delivered
- `AT_DESK` + off hours → "Your day off — brief queued when you want it"
- `MEETING` → brief held until meeting ends
- `SLEEPING` / `AWAY` → compile brief, wait for state change

## Voice Output

Uses Piper TTS (local, free, fast) or Edge TTS (better quality). Integrated via Hermes `text_to_speech` tool or a direct API call.

**Platform considerations:**
- **Rack speakers** (desktop powered): direct audio output from the rack
- **Telegram voice messages**: TTS → audio file → send as voice message
- **Smart speaker integration** (future): cast to Google Home / Alexa

**Voice personality:**
- Natural, not robotic
- Brief, not verbose
- Warm, not cold
- Confident: "We crushed it" not "The system performed adequately"

## Overnight Morning Report Compiler (Gemini Validated Jul 23)

Build a dedicated cron/agent that runs between 2:00am and 6:00am to compile Brian's 6:30am morning report automatically.

**Source agents to query:**
1. Logbeagle — overnight anomaly summary from successbrian_os.logs
2. Librarian — what knowledge was gathered overnight
3. Financial System — latest research findings from brain.json
4. Oliabo-Lead — lead pipeline overnight throughput
5. DealsDesk — new deals surfaced overnight
6. Lyra — system health overnight (via outbox messages)

**Output:** Clean markdown at `/home/agents/workspace/reports/morning-report-YYYY-MM-DD.md` by 6:00am.

**Format:**
```
# Morning Report — <day> <date>

## Ecosystem Status
- Goals progress: [list goals hit/missed]
- New discoveries/ideas: [from fleet knowledge_bridge]
- Hot DealsDesk items: [top items to buy/resell]

## One Decision Needed
[Single question for Brian]
```

**Gemini validation:** This was validated in Collab Round 4. Gemini said: "Wasting human cognitive bandwidth on manual log aggregation when you're already running a distributed local AI fleet is a mismatch of resources." Build the automated compiler.

**Refined by Gemini (Round 7):** The morning brief is the #1 cognitive load reducer for Brian. "If an automated script compiles a single, clean executive summary by 6:30 AM detailing what ran, what failed, and what revenue actions occurred overnight, you eliminate 100% of morning diagnostic overhead."

### Phase 1 — Telegram Bus Reports (current)
- Wed/Thu 6:15am cron jobs deliver bus report via Telegram
- All agents push overnight results to PostgreSQL
- A `briefing-compiler` script or cron job queries all sources and builds the markdown brief
- Script pushes to `successbrian:outbox` for Telegram delivery

### Phase 2 — State-Triggered Briefing (Fridley)
- Presence detection triggers COMPILE phase on HEADING_DOWN
- Brief ready by the time Brian sits at desk
- Push to Telegram automatically on AT_DESK

### Phase 3 — Voice Briefing (Fridley + speakers)
- Same compilation pipeline
- TTS engine reads the brief through rack speakers
- Brian can respond: "Tell me more about the influencer" or "Brief me later"

### Phase 4 — Interactive Briefing (Fridley + mic)
- Two-way conversation
- "Read the full DealsDesk report"
- "Route it to Oliabo"
- "Remind me about the Bountiful Harvest meeting at 2pm"

## Compilation Script Pattern

```python
def compile_brief():
    brief = {}

    # Weather + traffic
    brief['weather'] = get_weather()
    brief['traffic'] = get_traffic()

    # Calendar
    brief['calendar'] = get_calendar_events()

    # DealsDesk overnight
    brief['deals'] = query_postgres("""
        SELECT * FROM marketplace_listings
        WHERE created_at > NOW() - INTERVAL '24h'
        ORDER BY buy_score DESC LIMIT 3
    """)

    # Oliabo pipeline
    brief['leads'] = query_postgres("""
        SELECT COUNT(*), status FROM people.people
        WHERE created_at > NOW() - INTERVAL '24h'
        GROUP BY status
    """)

    # System health
    brief['health'] = "All systems nominal"
    # Always check knowledge_bridge for Lyra reports:
    brief['lyra_issues'] = query_postgres("""
        SELECT id, sender, subject, urgency
        FROM altair.knowledge_bridge
        WHERE read_at IS NULL
        AND urgency IN ('critical', 'important')
        ORDER BY created_at DESC
    """)

    return format_brief(brief)
```

## Key Rules

1. **Pre-greeting ritual is mandatory.** See the ⚠️ MANDATORY section at the top. Read local time + schedule.md before any greeting. Never default to UTC or server time.
2. **Human-first.** Weather, traffic, calendar BEFORE system metrics.
3. **Stories over stats.** "Found an influencer with 150k" > "Processed 5,000 leads."
4. **One question.** Not a list. Brian decides one thing and moves on.
5. **Telegram has the rest.** Voice is the headline. Telegram is the deep dive.
6. **Day off = silence.** No briefings on days off.
7. **Recovery brief.** "Yesterday was a day off. Here's what accumulated."
8. **Check knowledge_bridge directly.** The A2A hub does NOT deliver Lyra's reports. PostgreSQL query is mandatory.
9. **Quality > speed.** 120s poll cycles are fine. Optimize for signal-to-noise ratio, not latency. A briefing that arrives 2 minutes late but only contains what matters beats one that arrives instantly but is full of noise.
10. **Filter everything.** Don't route routine ops, system metrics, or cron status to Brian. Handle silently. Only route: decisions you can't make, things you can't fix, and the scheduled bus reports.

## Pitfalls

- **A2A hub ≠ knowledge_bridge.** These are separate systems. Lyra writes to the PostgreSQL bridge table, not to A2A messages. Both must be checked.
- **Bus reports must not use markdown tables.** Telegram renders them poorly on phone. Bullet lists only.
- **Single question rule.** If a briefing has more than one question, Brian will reject it. Pick the most important one.
- **During Crew 2 hours: zero interruptions.** Briefings are queued, not delivered. Check `calendar.effective_day` to determine current state.
- **Noise kills trust.** Every irrelevant message trains Brian to ignore the channel. If you're not sure whether something needs his attention, it probably doesn't. Err on the side of silence and fix it yourself.
- **`calendar.effective_day` requires `altair` user.** Querying as `successbrian` returns `permission denied for schema calendar`. Use `-U altair`.
- **`system_operations_log` column is `error_message`, not `message`.** Key columns: `subsystem`, `action_type`, `status`, `error_message`, `payload` (jsonb), `timestamp`. No `event_type` or `message` columns.
- **`leads` table uses `name`, not `first_name`/`last_name`.** Single text field. Check schema with `\d leads` before querying.
- **Thursday = DealsDesk funding day.** Brian provides the weekly funding amount on Thursdays. Bus briefs on Thursday mornings should include the question when funding hasn't been set yet.
- **`dealsdesk-pipeline.service` no longer exists.** The active scanner is `dealsdesk-agent.service`. The old pipeline service was renamed/removed. Check with `systemctl list-units 'dealsdesk*'` to see what's actually running.

## Related Skills

- `presence-detection` — triggers the briefing via state machine
- `ecosystem-orchestration` — triage council, agent coordination
- `redis-a2a-integration` — A2A hub transport, Telegram delivery
- `intelligence-scouting` — market data brief variant; CoinGecko + Reddit + portfolio evaluator pattern lives there
- `daily-brief-news` — the news aggregator feeding `public.daily_brief_news` (crypto/AI/vibe-coding/open-source-AI/stock)
