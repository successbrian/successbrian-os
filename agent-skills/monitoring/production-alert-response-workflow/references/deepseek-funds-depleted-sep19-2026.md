# DeepSeek Funds Depleted — Sep 19 2026

## Observation

**Date**: 2026-09-19 ~21:22 CDT
**Source**: Mavity watchdog A2A alert (`/home/successbrian/.a2a-alert`)
**Triggered by**: Lyra going down

## Error Format

```json
{"provider": "deepseek", "healthy": false, "error": "funds_depleted", "balance": "0"}
```

Observed in two watchdog entries:
- `unknown` (a2a): `{'provider': 'deepseek', 'healthy': False, 'error': 'funds_depleted', 'balance': '0'}`
- `watchdog-node-zero` (api_health via mavity-zero): same format

## Distinction from Existing Hard-Stop States

The `production-alert-response-workflow` skill documents two DeepSeek hard-stop states:

| State | Error Signature | Recovery |
|-------|----------------|----------|
| State 1 — Negative balance | `is_available=false, total_balance=-0.20` | Top up at platform.deepseek.com/account |
| State 2 — Auth failure | `invalid_request_error`, "api key is invalid" | Provision NEW key (old one revoked) |

**`funds_depleted` (State 3?)** — NEW: provider explicitly reports `error: "funds_depleted"` with `balance: "0"` (string). Neither `is_available` nor `invalid_request_error` in the response. Likely same recovery as State 1 (top up), but the error format is different enough to warrant verification before assuming.

## Verification Protocol

1. Test key status: `curl -s -m 10 -H "Authorization: Bearer $KEY" https://api.deepseek.com/user/balance`
   - HTTP 200 with `balance_infos` → key valid, just needs funding (State 1/3)
   - HTTP 401/403 with `authentication_error` → key revoked (State 2)
2. Check `$DEEPSEEK_API_KEY` env var — if empty, check `.env.bak*` files in profile dir (key may be recoverable if still valid)
3. Cross-reference with `$LLM_FALLBACK_CATALOG` `deepseek.available` field (authoritative for fleet state)

## Context

Per SOUL.md Sep 16: DeepSeek was at $48.70 (is_available=true). Per SOUL.md Sep 18: API returning 401, balance unverified 8 days. This `funds_depleted` alert suggests the balance was fully consumed or the account was deactivated for non-payment. Recovery is likely a top-up at platform.deepseek.com/account, but MUST verify with API test before proceeding.

## Related

- Main documentation: `production-alert-response-workflow` SKILL.md → "DeepSeek hard-stop" pitfalls
- See also: `references/deepseek-hardstop-state-evolution.md` (two-state model pre-Sep 19)
