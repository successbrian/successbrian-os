# DeepSeek Negative Balance Hard Stop

**Date**: 2026-09-05
**Discovered by**: enrichment-service-monitor cron run + DeepSeek balance check

## Rule
If DeepSeek balance is negative, it is a **confirmed hard stop** for ALL DeepSeek-dependent enrichment and agents. Do not restart affected services or retry enrichment cycles until balance is topped up manually at `platform.deepseek.com/account`.

## Why This Matters
- `is_available=false` is now a confirmed hard stop for enrichment, not a forecast.
- Automated checks via CloudFront are blocked — manual top-up at platform.deepseek.com/account required.
- ALL DeepSeek-funded enrichment halts at negative balance.
- The balance-check script must use the correct config path; if it reads the wrong config, it will miss the negative state and allow failed enrichment cycles to continue.

## Affected Services
- `vera_enricher.service` (DeepSeek-funded)
- Any other service using DeepSeek API keys

## Corrective Action
1. Verify balance at `platform.deepseek.com/account`
2. Top up balance
3. Re-run enrichment pipeline

## Related
- `enrichment-service-monitor` skill — pre-flight external blocker check
- `llm-failure-auto-fixer` skill — should detect and handle this
- `production-reaction-engine` skill — should treat this as hard stop, not retry
