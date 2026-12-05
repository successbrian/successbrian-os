# Money Flow Taxonomy — Actual Implementation (Aug 23, 2026)

## Database Tables Created

| Table | Rows | Purpose |
|-------|------|---------|
| `money_flow` | 12 transactions (seed) + 103 reference rows | All transactions + reference metadata |
| `money_flow_systems` | 12 | System registry (owner, target, status) |
| `money_flow_stream_groups` | 39 | Group registry (target, description) |
| `money_flow_snapshots` | 111+ | Daily snapshots for trend tracking |
| `money_flow_agents` | 9 | API key management for agents |
| `money_flow_stream_groups` | 39 | Stream group definitions |

## System Counts (Aug 23, 2026)

| System | Owner Agent | Status | Target | Stream Groups | Streams |
|--------|-------------|--------|--------|---------------|---------|
| hardware_ecosystem | dealsdesk | live | $10,000 | 3 | 6 |
| ai_appliance_stack | dealsdesk,brian,content-specialist | live | $9,000 | 3 | 5 |
| gotbackup_mlm | gotbackup | building | $3,000 | 3 | 4 |
| oliabo_mlm | oliabo-lead | building | $3,000 | 4 | 4 |
| cryptostreemz_platform | cryptostreemz | pre-launch | $5,000 | 3 | 3 |
| trafficstreemz_platform | trafficstreemz | pre-launch | $5,000 | 3 | 4 |
| affiliate_partnerships | monetization-specialist | live | $5,000 | 3 | 9 |
| muncheye_intelligence | muncheye | planned | $5,000 | 4 | 4 |
| content_audience | monetization-specialist,content-specialist | live | $2,000 | 5 | 13 |
| real_estate_investing | real-estate-lead | planned | $5,000 | 4 | 15 |
| trading_desk | trading-desk | planned | $2,000 | 4 | 22 |
| incubator | meghan | holding | $0 | 3 | 13 |

**Total: 12 systems, 39 stream groups, 103 streams (99 at $0, 4 with seed data)**

## Views

| View | Rows | Purpose |
|------|------|---------|
| `vw_system_rollup` | 12 | CEO dashboard — system-level P&L vs targets |
| `vw_system_performance` | 39 | VP dashboard — group-level P&L |
| `vw_stream_performance` | 103 | Operator dashboard — stream-level transactions |

## Actual Transactions (Seed Data)

Only 4 legacy streams have real transactions:
- `hardware_sourcing_flipping`: $1,215 rev / $970 exp / $525 profit
- `ai_appliance_value_stream`: $1,992 rev / $620 profit
- `social_media_monetization`: $234.56 rev
- `affiliate_sales`: $147 rev

All 99 new granular streams: $0 revenue.