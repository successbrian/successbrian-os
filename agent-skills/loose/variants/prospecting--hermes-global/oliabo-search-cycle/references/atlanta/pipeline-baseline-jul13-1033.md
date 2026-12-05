# Pipeline Baseline — 2026-07-13 10:33 UTC

## Context

First cycle confirming pipeline at steady state (~420K contacts) after
the Jul 12 bulk seeding completed. Future cycles can compare against
this baseline to detect growth, stagnation, or regression.

## A2A Hub

- Known agents: 11 | Active: 8
- Hub uptime: 52,520s (~14.6h)
- Pending msgs: 65
- Action: re-registered (hub recovery)
- Orchestrators: meghan-alpha ✅, altair ✅ (both received reports)
- Near-miss variants: none

## Pipeline

| Metric | Value | Since Prev Cycle (06:09 UTC) |
|--------|-------|------------------------------|
| Pipeline contacts | 420,038 | +4 |
| Scraper leads (ecosystem_central) | 13,452 | +31 |
| Email coverage | 41,263 (9.8%) | +8 |
| Active events in DB | 20 | +5 |
| Sent (all time) | 147,808 to 6,439 unique | — |
| Opens | 4 (2 unique) | — |
| Open rate | 0.003% | 🔴 |

## Score Distribution

| Tier | Count | % |
|------|-------|---|
| Elite (90+) | 37,355 | 8.9% |
| Strong (70-89) | 2,121 | 0.5% |
| Good (50-69) | 66,684 | 15.9% |
| Baseline (40-49) | 144,376 | 34.4% |
| Weak (<40/NULL) | 169,502 | 40.3% |

## Enrichment Distribution (people.people.status)

| Status | Count |
|--------|-------|
| suspect | 175,222 |
| enriched | 43,236 |
| migrated_clean | 34,862 |
| discovered | 9,635 |
| verified_msv | 5,037 |
| no_contact_found | 4,148 |
| new | 2,637 |
| bad | 155 |
| hallucinated | 44 |

## Active Events (20 total, pipeline=oliabo_atlanta)

| Date | Event | Type |
|------|-------|------|
| Jul 15 | Healthcare & Business Networking | professional_networking |
| Jul 16 | Black Health Connect Q3 Mixer | professional_networking |
| Jul 17 | The Reset with Dr. Sherry | wellness_networking |
| Jul 18 | Lee Haney Games | fitness_festival |
| Jul 23 | Black in Wellness ATL Meet-Up | networking_mixer |
| Jul 25 | SOULWAVE Music & Wellness Festival | wellness_festival |
| Jul 25 | Sweet 16th Ice Cream & Wellness Festival | wellness_festival |
| **Jul 31** | **SCW Atlanta MANIA Fitness Pro Convention** | **conference** |
| Aug 5 | Healthcare & Business Networking | professional_networking |
| Aug 15 | Women's Wellness & Wealth Expo | expo |
| Aug 29 | Longevity, Wellness & Biohacking Expo | expo |
| Sep 12 | Black Men Wellness Day Atlanta | health_equity |
| Sep 13 | Eben Ezer French SDA Health Fair | health_fair |
| Sep 16 | Health Connect South | professional_networking |
| Sep 18 | Runningman Festival | wellness_festival |
| Sep 18 | BioFest Atlanta | wellness_expo |
| Oct 10 | Community Wellness Day — Newnan | community_health_fair |
| Oct 11 | FitLife EXPO | expo |
| Oct 31 | 12th Annual Healthy Living Expo | expo |
| Nov 10 | Sandy Springs Senior Expo | expo |

## Signals

1. 🔵 Scraper leads growing (+31/cycle) — discovery pipeline active
2. 🔵 Hub queue draining (-20 msgs)
3. 🟡 5 new events added to DB since Jul 12 — event discovery working
4. 🟡 Pipeline at steady state (+4 contacts/cycle)
5. 🔴 Open rate 0.003% — systemic deliverability issue
6. 🔴 Only 1.5% of pipeline contacted (6,439 / 420,038)
