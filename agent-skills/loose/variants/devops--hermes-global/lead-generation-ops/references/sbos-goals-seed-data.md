# SBOS Goals — Initial Seed Data (Jun 8, 2026)

*Copied from archived `sbos-goals` skill.*

## Agents Registered (from A2A hub at 100.118.196.66:18087)

| Agent | Role | Host | Status |
|-------|------|------|--------|
| altair | main-assistant | k11-alpha | active |
| vera | enricher | foxtrot4 | active |
| lyra | workflow-organizer | k11-alpha | stale |
| meghan-alpha | ceo | k11-alpha | stale |
| meghan-ceo | ceo | gamma | offline |
| oliabo-edina | city-scout | k11-alpha | active |
| oliabo-chicago | city-scout | node-zero | offline |
| oliabo-atlanta | city-scout | node-zero | offline |
| oliabo-nashville | city-scout | node-zero | offline |
| dealsdesk | deals | k11-alpha | offline |
| watchdog-alpha | watchdog | k11-alpha | active |
| watchdog-node-zero | watchdog | node-zero | active |
| revenue-engine | revenue | node-zero | active |
| garnet | webhook-listener | gamma | offline |

## Goals (12 total)

### Critical Path (June 1 deadline)
1. **CryptoStreemz V1** — Staging server live, payment integrations, CRM integration
2. **ContactFlowCRM V1** — Auth completion, onboarding flow, vibe match UI
3. **Content Factory → Viral clips** — Script drafts, 30-sec clips on schedule

### Lead Generation
4. **Fill Oliabo Edina Event (June 11)** — 500K leads target
5. **Oliabo Chicago Campaign** — 1M leads target
6. **Oliabo Atlanta Campaign** — 1M leads target
7. **Oliabo Nashville Campaign** — 500K leads target

### Enrichment
8. **Enrich Edina Leads** — Holehe on emails, Maigret on handles
9. **Enrich All Raw Leads** — Process 164K leads_raw through OSINT pipeline

### Content & Social
10. **Content Factory Social Pipeline** — Scheduled posting, clipping, platform management

### Infrastructure
11. **Deploy Vera Enrichment System** — Foxtrot4 setup, task queue, reporting protocol

### Revenue
12. **Oliabo MLM Revenue Pipeline** — Sales from Edina events, commission tracking

## Tasks (enrichment-wave-1)

| ID | Goal | Title | Agent | Priority |
|----|------|-------|-------|----------|
| 1 | 8 | Holehe — Hawaii 12K Emails | vera | HIGH |
| 2 | 9 | Maigret — 20K Handles (leads_raw) | vera | CRITICAL |
| 3 | 9 | Maigret — 5K Usernames (leads_enriched) | vera | MEDIUM |
| 4 | 9 | Holehe — 34K Emails (leads_enriched) | vera | CRITICAL |
| 5 | 11 | Foxtrot4 Capacity Benchmark | vera | HIGH |

**Execution order:** Task 5 (benchmark) first, then tasks 2+4 (critical), then 1 (high), then 3 (medium).

## Seed DDL Reference

See `references/sbos-goals.md` for the full DDL sketch. The complete schema includes triggers for auto-logging status changes into `sbos.event_log`.
