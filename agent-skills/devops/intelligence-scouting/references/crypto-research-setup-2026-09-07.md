# Crypto Research Setup — 2026-09-07

## Hermes Agent Profile: onetrade
- **Path:** `~/.hermes/profiles/onetrade/`
- **Config:** `kilo-auto/free` via kilocode, with ollama/qwen2.5:7b fallback
- **Skills:** none
- **Cron/state:** state files only (`ticker_heartbeat`, `ticker_last_success`, `gateway.heartbeat`)
- **Status:** functional profile but no research instructions, no SOUL.md, no skills

## Existing Seed Data (do not recreate)
| File | Purpose |
|---|---|
| `/home/successbrian/scripts/crypto_intel_seed.py` | Seeds 16 projects + 10 influencers into Postgres |
| `/home/successbrian/scripts/crypto_prospects.json` | YouTube/podcast prospect emails for outreach |
| `/home/successbrian/scripts/sql/crypto_intelligence_schema.sql` | Full 8-table schema |

Seed data covers: OneTrade, Arbcore, TGI AG, Trust Gold International, Aurum Foundation, DSJ Exchange, Aevos, OxusTech, Xfusion, AEOS Technologies, NodeLink, Set4Life Agency, Xosialx, PO Wealth Sharing, Mining Race, 9MC, Liyeplimal.

## AnythingLLM Workspaces (as of Sep 7)
16 workspaces exist. None dedicated to crypto research. Closest is `CryptoStreemz` (MLM skin, not intel). A new `crypto-research` workspace is needed if the agent should query ingested intel via RAG.

## Research Targets
1. **OneTrade** — primary; exit-scam tracking, withdrawal status, promoter activity, reboot signals
2. **OxusTech** — new MLM crypto scheme; founders, Telegram groups, tokenomics, regulatory exposure
3. **Neo bank** — new target; domain unclear, needs first-pass scoping

## Recommended Profile Name
`crypto-scout` (class-level, not platform-specific). Keeps the agent reusable beyond OneTrade.
