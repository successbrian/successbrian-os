# Ecosystem Analysis — Aug 30, 2026 06:08 CDT (6AM Revenue Scan)

## Schema Permission Map Confirmed
The role→table permission map in the skill was validated and expanded:
- `mavity_scout`: marketplace_listings ✓, content_ideas ✓ — confirmed via actual queries
- `memory_writer`: deal_pipeline ✓ — confirmed; 7,544 rows visible, 2,502 GRADED
- `mavity_admin`: deal_pipeline ✓ — confirmed
- `altair` role: CANNOT read `public.deal_pipeline` (permission denied) but CAN read `dealsdesk.deal_pipeline` (CRM pipeline)
- **crypto_intel_log completely inaccessible** — all roles denied. No role found with access. Crypto intel pipeline is orphaned/permissionless.

## Marketplace Listings Audit
- 37,513 total / 903 active / 2,811 STEAL+INSANE tier
- **BUG FOUND**: Top STEAL deals (99%-off) are I/O brackets and case parts with inflated market_value ($644 for $4 bracket)
  - "Low Profile Bracket for Nvidia RTX A2000" — $4 vs $644 market_value = 99.39% discount, classified STEAL
  - "Supermicro I/O Shield" — $10 vs $450 market_value = 97.71% discount, classified STEAL
  - No actual GPUs (MI50, V100, H100, A100, RTX 3090/4090/5080) in top discount results
- **Root cause**: market_value being set to a fixed baseline ($644) for non-GPU items, poisoning deal_tier
- **Action needed**: DealsDesk needs to audit market_value assignment for parts vs actual hardware

## Deal Pipeline — DIDS Engine Confirmed Working
- 7,544 total deals | 0 newly discovered | 2,502 GRADED | 0 waiting to be graded
- **DIDS scoring IS wired** — dids_score column populated (confirmed on Beelink SER8: 170.77, Samsung DDR5: 9000.0)
- Top graded deals:
  - Samsung 32GB DDR5 ECC: $1 → $90 resale | dids: 9000.0 | Aug 27
  - Mellanox ConnectX-4 NIC: $5 → $35 resale | dids: 700.0 | Aug 27
  - Beelink SER8 (Ryzen 7 8845HS): $325 → $555 | dids: 170.77 | Aug 30 02:56
- Pipeline is current — no backlog of undiscovered deals

## Content Ideas Pipeline — Stalled
- 110 total ideas | 0 approved | 0 published | all stuck in "suggested" status
- Last idea added: Aug 26 05:12 — 4 days stale
- Source: all from `dealsdesk` agent
- **Action needed**: Content-monolith pipeline needs restart; dealsdesk generates but nothing approves

## Crypto Intel Log — Completely Blocked
- No role can read this table — all queries return `permission denied`
- Intel source for CryptoStreemz fraud_ticker revenue stream is inaccessible
- **Action needed**: Brian must grant permissions to appropriate role (gamma_agent? mavity_admin? dedicated role?)

## Key Connections Confirmed
- `public.marketplace_listings` → source: `gamma_fleet`, `mavity_scout`, `memory_writer` can query
- `public.deal_pipeline` → source: `memory_writer`, `mavity_admin` can query (mavity_scout CANNOT)
- `public.content_ideas` → source: `mavity_scout` can query
- `altair.a2a_agents` → A2A hub registry (3 agents registered, ~16 gateways running)
