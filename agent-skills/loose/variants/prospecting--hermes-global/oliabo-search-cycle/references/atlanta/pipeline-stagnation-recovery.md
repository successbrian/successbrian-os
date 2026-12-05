# Pipeline Stagnation Recovery — Atlanta Scout

**⚠️ STALE — written for 40K pipeline (Jul 8). Pipeline now at 420K (Jul 13).**
**See `references/pipeline-maturity-assessment.md` for current guidance.**
**This file kept for historical tracking of the early plateau pattern.**

## Context (Historical)

As of 2026-07-08, the oliabo_atlanta pipeline was **flat at 40,068 leads for 3 consecutive cycles** (triggering `pipeline_growth_stalled`). This plateau followed the +8,441 single-cycle NPI suburb crawl surge that brought the pipeline from 31,627 → 40,068. Organic discovery appeared to have stalled.

Current state (Jul 13): **420,034 leads, flat for 10+ consecutive cycles.** The dynamics are fundamentally different — see maturity assessment for the full analysis.

## Historical Top Sources (40K era)

| Source | Count | Type |
|--------|-------|------|
| legacy_atlanta_ajc | 9,942 | Obituary extraction |
| npi_atlanta | 5,793 | NPI provider crawl |
| frazer_cms_funeral_atlanta | 1,938 | Obituary extraction |
| npi_atlanta suburbs | ~3,300 | NPI suburb crawl (exhausted) |

**Gap (then vs now):** In the 40K era, top sources were backlog extraction. Now at 420K, all known external sources are tapped. The gap shifted from "what sources can we add" to "how do we link scraper output into the pipeline" (see fleet-health-states.md — persistent scraper-pipeline gap).

## Email Outreach (Historical vs Current)

**Then (Jul 8):** 2,479 contacts with email addresses, 0 emails sent.
**Now (Jul 13):** 41,258 contacts with emails, **145,118 emails sent.**

The email pipeline IS active. The bottleneck shifted from "no sending" to:
1. **41K with email vs 379K without** — 90% of pipeline is phone-only or name-only
2. **145K sent vs 41K recipients** — heavy multi-send on the same recipients (avg ~3.5 sends/person)
3. **Score distribution shift** — enrichment is happening externally (see fleet-health-states.md)

## Events Calendar (Still Current — Jul 13)

The upcoming event calendar, originally part of the recovery plan, remains accurate:
| Date | Event | Prospecting Angle |
|------|-------|-------------------|
| Jul 15 | Healthcare & Business Networking — Strive | Health professionals, holistic practitioners |
| Jul 16 | Black Health Connect Q3 Mixer | Wellness community leaders, health advocates |
| Jul 17 | The Reset with Dr. Sherry — Luxury Wellness | High-net-worth wellness consumers |
| Jul 18 | Lee Haney Games 2026 | Fitness competitors, trainers, gym owners |
| Jul 23 | Black in Wellness ATL Meet-Up | Wellness entrepreneurs, brand partners |
| Jul 25 | SOULWAVE Music & Wellness Festival | Festival vendors, wellness exhibitors |
| Jul 31 | SCW Atlanta MANIA Fitness Pro Convention | **HOT** — fitness pros, trainers, studio owners |

## Platform Discovery (Stale — Needs Refresh)

The original Oliabo IG account references may be outdated. Check current:
- Oliabo brand partner stories or shoutouts in the Atlanta area
- Any Atlanta-specific events Oliabo is sponsoring or attending
- Brand partner recruitment events
