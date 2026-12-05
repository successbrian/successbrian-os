# DeepSeek Balance Monitoring Patterns

## Checking Balance
- Primary: `bash /home/successbrian/scripts/check-deepseek-balance.sh`
- Alternative: Direct API call to `platform.deepseek.com/account` (requires API key)
- Fallback: Consult `llm_fallback_catalog.json` for provider status

## Burn Rate Prediction
- Monitor balance hourly to calculate burn rate (USD/hr)
- Example: If balance drops 4.60 over 2 hours → burn rate = 2.30/hr
- Time to hard stop ≈ current_balance / burn_rate
- When projected time to hard stop < 2 hours, begin preparatory actions:
  * Verify free fallback chain is active (kilo-auto/free, etc.)
  * Notify team of impending DeepSeek hard stop
  * Check that non-Dependent processes can continue operating

## Hard Stop Indicators
- Balance < 0 (negative balance)
- `check-deepseek-balance.sh` returns `DEEPSEEK_STATUS=DEPROVISIONED`
- API returns HTTP 401 (auth failed) or 402 (payment required)
- Dependent metrics stop updating despite healthy processes (vera_throughput, msv_enrich_*, email_engagement.*)

## Recovery Procedure
1. Manual action required at `platform.deepseek.com/account`
2. For negative balance: top up account
3. For DEPROVISIONED: create new account and API key
4. For HTTP 401: regenerate API key
5. After resolution, verify balance > 0 and is_available=true before restarting dependent services