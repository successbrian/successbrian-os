# A2A Hub Agent Wiring: Lessons Learned

## The Single Token Architecture

**Goal:** All agents send messages to Brian through one Telegram token (Meghan's). Brian replies to any agent through the same token.

**How it works:**
1. Agent publishes to A2A hub (message/send or message/broadcast)
2. A2A bridge reads agent inbox or broadcast, forwards to Brian via Redis outbox
3. Meghan's Telegram daemon picks up the Redis message, delivers to Brian
4. Brian replies → Telegram daemon writes to `successbrian:inbox:<agent>`
5. Redis inbox bridge forwards to A2A hub as directed message to the agent

## Three Agents Wired Jul 21, 2026

| Agent | A2A ID | Method | Data Source |
|-------|--------|--------|-------------|
| DealsDesk | `dealsdesk` | a2a-agent-bridge (systemd) | PostgreSQL `marketplace_listings` |
| RealEstate-Intel | `real-estate-intel` | a2a-agent-bridge (systemd) | PostgreSQL `opportunity_mine` |
| Oliabo-Lead | `oliabo-lead` | a2a-agent-bridge (systemd) | Log directory monitoring |

**All managed by:** `a2a-agent-bridge.service` at `/home/successbrian/scripts/a2a-agent-bridge.py`

## Triage Council — Supervisors Read ALL Traffic

**Supervisors registered on hub:** `altair`, `meghan-alpha`, `mavity-zero`, `supervisors`

The bridge polls the `supervisors` inbox every 30 seconds to capture ALL broadcast traffic. This ensures no message is missed.

**Filtering rule:** 
- Altair fixes infrastructure issues
- Meghan handles strategy/CEO-level decisions  
- Mavity monitors health
- Only blockers that can't be resolved reach Brian

**Quality over speed:**
- Poll cycles are 120s (not faster) — reliability beats latency
- A message that arrives 2 minutes later but always arrives is better than instant with occasional drops
- Filter aggressively: routine status updates, cron completions, and "all clear" reports stay in the background
- Brian sees only: scheduled bus reports, things needing his decision, things I couldn't fix
- "If in doubt, fix it myself before routing it to Brian" is the default posture

## The Retired Service Noise Problem

When Lyra reports "service failures," some are NOT real failures:

| "Failed" Service | Reality |
|-----------------|---------|
| msv-redis-bridge | Intentionally dead — replaced by unified pipeline |
| pf-familytreenow | Intentionally dead — replaced by unified pipeline |
| pf-fastpeoplesearch | Intentionally dead — replaced by unified pipeline |
| people-discovery-api | Binary missing — needs human decision |
| vera-enricher | Normal — queue-draining worker that exits when no tasks (FIXED Jul 21 to stay alive) |
| maigret-enricher | Code crash bug (FIXED Jul 21) |

**Lesson:** Before investigating a "failed" service, check its unit file. If `ExecStart=/bin/false` or description says "DEAD — replaced by...", it's intentionally retired. Disable the service and move on.

## Workers Must Be Persistent Daemons

**Rule:** Every worker that processes tasks from a queue MUST run as a persistent daemon. Never exit when the queue runs dry.

**Bad pattern:**
```python
while True:
    task = fetch_next_task()
    if not task:
        break  # EXITS! Next task waits for restart
    process(task)
```

**Good pattern:**
```python
import signal
shutdown = False

def handle_sigterm(sig, frame):
    shutdown = True

signal.signal(signal.SIGTERM, handle_sigterm)

while not shutdown:
    task = fetch_next_task()
    if not task:
        time.sleep(30)  # Sleep, don't exit
        continue
    process(task)
```

Also: long `time.sleep(N)` calls should be broken into 1-second chunks so SIGTERM is responsive:
```python
for _ in range(N):
    if shutdown: break
    time.sleep(1)
```

## Agent Name Mapping

| Redis inbox key | A2A hub ID | Notes |
|-----------------|------------|-------|
| meghan | meghan-alpha | Main CEO agent |
| altair | altair | Infrastructure |
| dealsdesk | dealsdesk | Deal hunter |
| real-estate | real-estate-intel | Real estate intelligence |
| oliabo-lead | oliabo-lead | Lead pipeline |
| lyra | lyra | Health monitor |
| vera | vera | Social media enricher |

## Hub Status (Jul 21, 2026)

- **Live hub:** node-zero at `100.118.196.66:18087` (v3.0.0)
- **Dead hub:** `100.118.53.47:18087` (old alpha hub, defunct)
- **Total registered:** 19 agents (incl. test-agent — clean up later)
- **Active:** dealsdesk, real-estate-intel, oliabo-lead, altair, meghan-alpha, mavity-zero, supervisors, instagram-scraper
- **Offline (stale):** oliabo-atlanta, oliabo-chicago, oliabo-duluth, oliabo-fresno, oliabo-mankato, oliabo-nashville, oliabo-rochester-scout
