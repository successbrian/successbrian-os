# Daily Send Cycle — Edina Oliabo

## Timeline

```
3:00 AM  ── Overnight enrichment begins
             │
             ├── Load top 350 unsent Edina prospects (lead_score >= 40, geo:edina_25mi)
             ├── For each person (every ~15s):
             │     ├── holehe: check email across 121 services → status = valid | invalid
             │     ├── maigret: find social profiles → store in social_profiles
             │     ├── SearXNG: search web for mentions → store in urls
             │     └── Score adjustment: apply bonuses, check elite gate
             │
             └── Result: 350 prospects fully vetted by send time

6:00 AM  ── Send begins (weekday)
9:00 AM  ── Send begins (weekend)
             │
             ├── Query: holehe_status='valid', lead_score >= 40, unsent
             ├── ORDER BY lead_score DESC LIMIT 250 (350 on test days)
             │
             └── For each person (every 45-60s):
                   ├── Deep research: pull all known data (occupation, interests,
                   │   social profiles, urls, bios, connections, SearXNG fresh)
                   ├── Write unique personal email referencing findings
                   ├── Send via smtp.gmail.com (oliabo.edina@gmail.com)
                   ├── Log to email_tracking with tracking pixel
                   └── Log to conversations table

~10:30am ── Send completes (weekday)
~1:30pm  ── Send completes (weekend)

All day  ── Reply handling
             ├── Inbox check every 30 minutes
             ├── Opens tracked via pixel → email_tracking
             └── Replies flagged → Followup agent handles
```

## Cron Jobs (under oliabo-edina profile)

| Job | Schedule | Script | What it does |
|-----|----------|--------|-------------|
| overnight-enrichment | `0 3 * * *` | `overnight-enrichment.py` | holehe + maigret + SearXNG on top 350 Edina prospects |
| edina-send-weekday | `0 6 * * 1-5` | `edina-june25-send.py` | Send 250 personalized emails |
| edina-send-weekend | `0 9 * * 0,6` | `edina-june25-send.py` | Send 350 personalized emails (test days) |
| obit-miner | `0 9 * * *` | `obit-miner-v2.py` | Daily Legacy.com obituary pull |
| inbox-check | `*/30 8-20 * * *` | `inbox-reply-check.py` | Check Gmail for replies |

## Scoring at Send Time

The send script does NOT trust the DB score blindly. It runs its own research function that:

1. Queries the person's full record (occupation, interests, mlm_companies, tags, scores)
2. Checks social_profiles from maigret
3. Reads bios, urls, personal_connections
4. Runs a fresh SearXNG search
5. Dynamically adjusts the score based on findings
6. Updates the score in the database if it changed
7. Returns the adjusted score

This means the score changes over time as more data is discovered. A person scored 40 three days ago might be 68 today after research.

## Email Construction

Each email is written from scratch — no template. The opening line references something personal found during research:

- Health/wellness occupation → "With everything you do as a [nurse/doctor/coach]..."
- MLM background → "I see you have experience in the industry..."
- Social profile found → "I noticed your [Instagram/Twitter]..."
- Online mention → "I was reading about you and saw..."

Signed as **"Meghan, Brian Lathe's AI Assistant"** on followups. For initial invites, signed warmly but professionally.

## Tracking

Every email includes a 1x1 tracking pixel:
```
http://successbrianvps.com:7777/edina?open=MMDDemail_id
```

Opens log to `people.email_tracking` with IP, user agent, timestamp. The Followup agent queries this table the day after each event to send followups to everyone who opened.
