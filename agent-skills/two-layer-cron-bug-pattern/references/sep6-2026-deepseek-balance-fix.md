# DeepSeek Balance Negative Hard Stop — Fix Deployed Sep 2026

## Trigger
DeepSeek API balance went NEGATIVE (−$0.35 @ 2026-09-06 22:40 UTC). `is_available=false` is now a **confirmed hard stop** for enrichment, not a forecast.

## What Was Wrong
`scripts/check-deepseek-balance.sh` was reading from the wrong config file, failing to detect negative balances before enrichment runs started.

## Fix Deployed
- Corrected the config path in `check-deepseek-balance.sh` so it reads from the proper location
- Automated balance checks now correctly detect negative balance **before** enrichment runs
- All DeepSeek-funded enrichment halts at negative balance (hard stop, not merely blocked/forecast)

## Key Fact
- Balance −$0.35 is a **hard stop** requiring manual top-up at `platform.deepseek.com/account`
- CloudFront blocks automated balance checks — manual intervention required
- Background drain continues even during quiet windows (~$7.5/hr)

## Verification
- Post-fix: balance check correctly returns negative status before enrichment cycles
- Cycle #1177 ran with balance-aware safeguards in place

## Session Reference
This session confirmed the two-layer cron bug pattern interaction: DeepSeek negative balance prevents enrichment even when cron jobs appear healthy (Layer 1 ok, Layer 2 blocked by external dependency).