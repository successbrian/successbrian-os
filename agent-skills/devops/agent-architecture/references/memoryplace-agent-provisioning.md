# MemoryPlace Agent — Product Reseller Provisioning Example

Created June 13, 2026 — the second Product Reseller Agent after Got Backup.

## Product Research

**Source:** memoryplace.com (via curl + sed HTML stripping)

**What it is:** Photo/video crowdsourcing platform for events. Guests scan a QR code or click a direct link → snap photos/videos → everything drops into the host's account in real-time. "Like having hundreds of videographers working for you."

**Pricing:** Free trial → Standard $8/mo (25GB, 5 events) → Elite $12/mo (100GB, 10 events) → Pro $35/mo (1TB, unlimited events)

**Company:** GVO (Global Virtual Opportunities), Schertz TX — 18 years in business. Same team as Got Backup: Joel Therion (CEO), Mike Potvin (COO).

**Reseller play:** Bundled as an "Extra Tool You Can Resell" in GBU Pro. Brian has GBU Pro → can resell MemoryPlace.

## Dual Purpose
1. **Direct revenue** — sell MemoryPlace subscriptions to event organizers
2. **Lead gen for Got Backup** — every event attendee who scans the QR is a warm lead for Brian's backup business

## Target Verticals
- Wedding photographers & venues
- Event photographers (corporate, galas, fundraisers)
- Dance/sports parents — the "every parent at the game has photos on their phone" angle
- Teachers & Sunday school teachers
- Pastors & youth group leaders
- Convention & community event organizers
- Real estate agents (open house photo capture)

## Provisioning Details

**Profile:** `~/.hermes/profiles/memoryplace/`

**No gateway daemon** — runs entirely via cron (one-shot jobs with `context_from` chaining). Product reseller agents don't need A2A registration or persistent gateways.

**AGENTS.md contents:**
- Product description and pricing
- Target verticals (market segments, not cities)
- Lead scoring 00-99 (Relevance + Contactability + Event Frequency + Budget Signal)
- Outreach workflow: 450/day (50 web + 400 DB)
- Blog content strategy (4 categories: problem/solution, comparison, vertical-specific, case studies)
- Video content strategy (TikTok/Reels/Shorts)
- Social media teases (10 one-liners, 5 meme concepts, carousel format, vertical-specific angles)
- Monthly photo event strategy (dogfood the product monthly — post QR, collect photos, curate, invite)

**SOUL.md:** Enthusiastic product evangelist tone. Knows the product cold. Prospecting-first mentality.

**Scout script:** `scripts/mp_scout.py` — connects to people_unified via Unix socket as successbrian, finds pipeline-free prospects with email/phone, scores them. Also does web research via SearXNG/curl.

## DB Access
- `people_unified` accessible only via Unix socket as `successbrian` (see `references/people-unified-db-access.md`)
- 1,489 pipeline-free event-related prospects found in initial scan
- Biggest buckets: school staff (944), sports orgs (289), church staff (215)

## Multi-Pass Cron Chain
7 passes over 3 days, each building on the previous via `context_from`:

1. **Sat 7am** — Initial research, product study, first prospect batch
2. **Sat 12pm** — Score prospects, monthly event concept, blog outlines
3. **Sat 6pm** — Expand prospects, refine, social memes
4. **Sun 12pm** — Deep-dive: full event content calendar (months 1-6)
5. **Sun 6pm** — Polish, testimonials, competitive comparison
6. **Mon 12pm** — Final review, verify scores
7. **Mon 9pm** — FINAL COMPILE: complete launch package

This pattern avoids the need for a persistent gateway — each job runs independently with profile awareness.

## Key Technical Learning: psycopg2 % Escaping
When using psycopg2 with SQL LIKE patterns containing `%`, the driver interprets them as parameter markers. Fixed by escaping `%` to `%%` or using parameterized LIKE. See `systematic-debugging/references/psycopg2-percent-escaping.md`.
