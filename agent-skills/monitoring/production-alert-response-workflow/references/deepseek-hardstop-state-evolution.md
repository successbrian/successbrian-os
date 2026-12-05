# DeepSeek Hard-Stop — State Evolution

Sep 18–19 2026: The DeepSeek API key has gone through two distinct hard-stop states. Each state requires a different recovery path and different escalation messaging to Brian.

## State 1: Negative Balance (Sep 14–18)

- **Symptom**: `curl -H "Authorization: Bearer $KEY" https://api.deepseek.com/user/balance` returns HTTP 200 with `{"is_available": false, "balance_infos": [{"currency": "USD", "total_balance": "-0.20", "granted_balance": "0.00", "topped_up_balance": "-0.20"}]}`
- **Root cause**: Key is valid and recognized by the API, but has been depleted below zero (over-spent)
- **Recovery**: Top up balance at platform.deepseek.com/account. Key remains the same.
- **Escalation message**: "DeepSeek balance is negative — fund the existing key at platform.deepseek.com/account"
- **Cascade**: Vera enrichment blocked → email 0 enriched → revenue velocity_events dead

## State 2: Authentication Failure (Sep 19 2026)

- **Symptom**: `curl` returns HTTP 401/403 with `{"error": {"message": "Authentication Fails, Your api key: ****ed97 is invalid", "type": "authentication_error"}}`
- **Root cause**: Key has been rotated/revoked by DeepSeek (possibly due to policy violation, auto-expiry, or manual rotation). The key in `.env.bak` that was $48.70 available on Sep 16 is now REJECTED.
- **Recovery**: Provision a completely NEW API key at platform.deepseek.com/account. Add to active `.env`. The old key cannot be recovered or topped up — it is invalid.
- **Escalation message**: "DeepSeek API key has been revoked/rotated — authentication fails. A NEW key must be provisioned at platform.deepseek.com/account and added to the active .env file."
- **Cascade**: Same as State 1 (Vera → Email → Revenue), plus MSV enrichment service may go inactive

## Diagnostic

```bash
curl -s -m 10 -H "Authorization: Bearer $DEEPSEEK_API_KEY" https://api.deepseek.com/user/balance
```

Interpretation:
- HTTP 200 + `is_available: true` → key healthy
- HTTP 200 + `is_available: false` + negative balance → State 1 (fund existing key)
- HTTP 401/403 + `authentication_error` → State 2 (new key required)
- Connection timeout → network issue, not key issue

## Key File Locations

- Active: `/home/successbrian/.hermes/profiles/altair/.env` (currently empty for DEEPSEEK_API_KEY)
- Backup: `/home/successbrian/.hermes/profiles/altair/.env.bak` (key present but returns auth failure as of Sep 19)

## Impact

Both states produce identical cascade symptoms (Vera 0 → Email 0 → Revenue 0). Recovery path differs entirely based on error type. Always test the key before recommending recovery.
