# Enrichment-People Heartbeat — 2026-09-16 22:35 CDT

## Summary
- 20 records enriched (occupation only) via qwen2.5:7b at 127.0.0.1:36909
- 0 emails, 0 phones, 0 addresses (no source data for 24h records)
- Quality gate: 100% occupation pass, 0% contact field pass (N/A — no data)
- Write-back: altair.second_brain + altair.knowledge_bridge + altair.agent_dreams (altair DB)

## Schema Discovery
- Task spec says `people_unified.people` — LIVE schema uses `people.people` (people schema)
- msv_queue permission denied for successbrian — gamma_fleet owned
- All 24h records are Edina MN directory scrape duplicates (people_discovery_swarm)
- people.emails has 9 records linked to 24h person_ids but none complete

## Key Insight
Second-brain tables (second_brain, knowledge_bridge, agent_dreams) live in `altair` DB (successbrian), NOT `people_unified`. The people_unified DB does NOT have an altair schema.

## Permission Map
See references/permission-map.md in enrichment-people-heartbeat skill.
