# Ecosystem Communication Policy

Established June 17, 2026 — ecosystem-wide shift from A2A noise to PostgreSQL routine.

## Rule

- **A2A** = URGENT ONLY. Someone needs to act NOW. Agent down, credits depleted, pipeline stalled, discrepancy detected, escalation.
- **PostgreSQL** = ROUTINE. Heartbeats, status reports, throughput stats, snapshots. Can wait 15 minutes for someone to read it.

## Decision Threshold

"Does someone need to act on this right now?"

Yes → A2A. No → PostgreSQL.

## Examples

| Event | Channel |
|-------|---------|
| Vera enrichment worker dead | A2A to Lyra |
| Throughput dropped 10% | PostgreSQL snapshot |
| DeepSeek credits depleted | A2A to Meghan-Alpha, Lyra, Altair |
| 500 leads enriched in last hour | PostgreSQL |
| Discrepancy in agent report | A2A with raw evidence |
| Daily summary | Email (1200 UTC) |

## Why

The old ecosystem had thousands of A2A noise messages — watchdogs flooding false alerts, agents reporting routine status, heartbeats every 2 minutes. This drowned real signals. The shift moves routine jabber to PostgreSQL where it's queryable but doesn't interrupt. A2A becomes a pager, not a feed.
