# Comprehensive 100-Stream Income Taxonomy — Aug 23, 2026

## Context
This session expanded the 4-stream money_flow taxonomy to 100 granular streams across 4 tiers, matching the actual breadth of Brian's revenue ecosystem.

## Files Created This Session
- `/tmp/comprehensive_taxonomy.md` — Full taxonomy with 100 stream keys
- `/tmp/workspace_audit.md` — AnythingLLM workspace → revenue mapping
- `/tmp/taxonomy_proposal.md` — Initial 5-stream proposal (superseded)

## Schema Changes Applied

### 1. Category CHECK Constraint
Expanded from 4 values to 100 stream keys covering:
- **Hardware** (5): pallet_sourcing, component_harvest, build_systems, flip_sales, ai_appliance_hw
- **AI Appliance** (4): hardware_sales, coaching_90day, courses, consulting
- **GotBackup** (4): personal_sales, team_override, lead_system, training_products
- **Oliabo** (4): personal_sales, team_override, brand_ambassador, lead_funnels
- **CryptoStreemz** (3): affiliate, subscription, skin_licensing
- **Evergreen Affiliate** (8): systemeio, gotbackup, oliabo, clonevoices, talkingphotos, amazonaep, ebayepn, tiktokshop
- **MunchEye** (4): evergreen, launch_jacking, jv_brokerage, launch_calendar
- **Brand Ambassador** (4): youtube, tiktok, newsletter, podcast
- **Social Media** (5): youtube_ads, rumble_ads, tiktok_creator, shorts_fund, sponsorships
- **Content** (4): blog_affiliate, seo_lead_gen, email_newsletter, course_sales
- **SaaS** (8): contactflowcrm, cryptostreemz, trafficstreemz, re_marketplace, people_pipeline, affiliate_tracker, lead_scoring, content_repurposer
- **Real Estate Tax Lien** (4): certificates, deed_sales, overage_claims, redemption_rights
- **Real Estate Mobile Home** (4): park_arbitrage, home_flipping, lot_rent, chattel_lending
- **Real Estate Wholesale** (3): assignments, dispositions_mls, dispositions_investor
- **Real Estate Education** (4): coaching, course_tax_liens, course_mobile_homes, lead_gen_service
- **Crypto** (5): spot_long, defi_yield, airdrop_farming, trading_bot, launchpad_alloc
- **Forex** (3): swing_trading, carry_trade, managed_account
- **Stocks/Options** (5): long_portfolio, wheel, vertical_spreads, 0dte_spy, earnings_plays
- **Commodities/Alternatives** (5): oil, gold, silver, private_credit, litigation_finance
- **Incubator** (6): cryptostreemz, contactflowcrm, trafficstreemz, re_marketplace, people_pipeline, affiliate_tracker
- **Personal Finance Tracking** (4): budget, net_worth, tax_optimization, retirement

### 2. Stream Tier CHECK Constraint
Added `pre-revenue` tier for incubator streams (6 total).

### 3. Reference Rows Inserted
100 adjustment rows with full ecosystem mapping (owning_agent, pg_database, pg_schema, pg_tables, n8n_workflow_ids, anythingllm_workspace_ids, code_repo_paths, stream_tier).

## Migration SQL
See `/tmp/comprehensive_taxonomy.md` for the full ALTER TABLE statements.

## Agent Ownership Mapping
New agents needed:
- `muncheye` — MunchEye intelligence (4 streams)
- `trading-desk` — Crypto, Forex, Stocks/Options, Commodities (18 streams)
- `crypto-specialist` — Crypto streams (5)
- `forex-specialist` — Forex streams (3)
- `options-specialist` — Options streams (5)

## Workspace Mapping
| Stream Category | AnythingLLM Workspaces |
|-----------------|------------------------|
| Hardware/AI Appliance | `dealsdesk`, `hardware-fleet`, `agent-ecosystem`, `content-seo` |
| GotBackup/Oliabo | `gotbackup`, `oliabo-campaign`, `agent-ecosystem`, `affiliate-promotion`, `content-seo` |
| CryptoStreemz | `cryptostreemz`, `agent-ecosystem` |
| Affiliate/MunchEye/Brand | `affiliate-promotion`, `content-seo`, `agent-ecosystem`, `muncheye` (new) |
| Social/Content | `content-seo`, `agent-ecosystem` |
| SaaS | `contactflowcrm`, `cryptostreemz`, `trafficstreemz`, `real-estate`, `people-pipeline` |
| Real Estate | `real-estate`, `people-pipeline`, `agent-ecosystem` |
| Trading | `personal-finance`, `agent-ecosystem`, `trading-desk` (new) |
| Incubator | All pre-launch workspaces |
| Personal Finance | `personal-finance` |

## Verification
```sql
SELECT stream_tier, COUNT(*) FROM money_flow WHERE transaction_type = 'adjustment' GROUP BY stream_tier;
-- primary: 34, secondary: 37, support: 23, pre-revenue: 6
```

## Next Steps (for future sessions)
1. Migrate existing transactions from 4 old streams to granular streams
2. Create missing agent profiles (muncheye, trading-desk, etc.)
3. Add missing AnythingLLM workspaces (muncheye, trading-desk)
4. Build tier-filtered dashboard views
5. Set up daily snapshot cron for trend tracking