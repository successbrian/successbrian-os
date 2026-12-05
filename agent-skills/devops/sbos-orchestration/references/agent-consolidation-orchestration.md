# Agent Consolidation Orchestration — Session Artifacts

## Goals Created

| Goal ID | Name | Initiative | Category | Priority | Owner |
|---------|------|------------|----------|----------|-------|
| 163 | Oliabo Lead Agent Consolidation | network marketing | network_marketing | high | oliabo-lead |
| 164 | Enrichment Pipeline Consolidation | Operations | infrastructure | critical | altair |
| 165 | Content & Outbound Suite Worker | Operations | outbound | high | altair |
| 166 | Revenue & CRM Suite Worker | Operations | income | critical | meghan-alpha |
| 167 | Infra & Provisioning Worker | Infrastructure Builds | infrastructure | high | altair |
| 168 | Agent Consolidation Orchestration | Architecture Flip | infrastructure | critical | altair |

## Issues Filed

| Issue ID | Title | Owner |
|----------|-------|-------|
| OLIABO-001 | Oliabo Lead Agent Consolidation | oliabo-lead |
| ENRICH-001 | Enrichment Pipeline Consolidation | altair |
| CONTENT-002 | Content & Outbound Suite Worker | altair |
| REVENUE-002 | Revenue & CRM Suite Worker | meghan-alpha |
| INFRA-002 | Infra & Provisioning Worker | altair |
| CONSOLIDATE-001 | Agent Consolidation Orchestration | altair |

## Kill List Targets

### Zombie Profiles (31)
- dead-mlm, muncheye, analytics-specialist, arbitrage-scout, bundle-scout, instagram-scraper, trafficstreemz, onetrade, vault-reader, memoryplace, watchdog-node-zero
- Multiple DealsDesk variants
- Multiple Oliabo city profiles (13 profiles -> 1)

### Zombie Services (4)
- openclaw-gateway (1.3GB RAM; highest priority kill)
- Three other `--replace` gateway instances

### Resource Savings
- RAM: approximately 5GB saved
- Profiles: 49 -> 8
- Services: 12+ -> 8
- Babysitting: constant -> minimal

## Migration Sequence

1. Week 1: kill zombies, merge Oliabo, merge Enrichment.
2. Week 2: build Content Suite.
3. Week 3: build Revenue Suite.
4. Week 4: build Infra Worker.
5. Ongoing: validate the eight-agent fleet.
