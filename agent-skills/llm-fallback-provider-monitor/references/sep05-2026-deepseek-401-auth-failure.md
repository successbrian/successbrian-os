# DeepSeek HTTP 401 Auth Failure — Sep 5, 2026

## Incident
DeepSeek balance check at 15:10 UTC returned:
- `status: "auth_failed"`
- `balance_rub: null`
- `balance_detail: "HTTP 401: Authentication Fails (auth header format should be Bearer sk-...)"`
- `chat_test: "HTTP 401: Authentication Fails (auth header format should be Bearer sk-...)"`

## Key Distinction
**HTTP 401 (auth_failed) ≠ HTTP 402 (insufficient balance)**
- 401 = invalid/expired API key, wrong format, or authentication error
- 402 = valid key but balance exhausted
- The watchdog script (`/home/successbrian/.hermes/scripts/deepseek_balance_watchdog.py`) monitors for 402 cascade — it would NOT catch 401

## Free Fallback Chain Status (Verified Working)
| Model | Status |
|-------|--------|
| `kilo-auto/free` | ✅ OK |
| `nvidia/nemotron-3.5-lightning:free` | ✅ OK |
| `minimax/minimax-m3:free` | ✅ OK |
| `stepfun/step-3.7-flash:free` | ❌ 503 Service Unavailable |

## Enrichment Impact
- `vera_enricher` correctly stopped per hard-stop guidance (process running but blocked by auth failure, not stopped)
- Enrichment workers using free model fallbacks
- All DeepSeek-funded enrichment halted at auth failure
- **Correct response**: Manual key review at platform.deepseek.com, NOT worker restart

## Watchdog Script
Location: `/home/successbrian/.hermes/scripts/deepseek_balance_watchdog.py`
- Runs every 30 minutes via cron: `*/30 * * * *`
- Detects HTTP 402 cascade (3+ jobs failing)
- Alerts via `altair.knowledge_bridge` table
- **Does NOT detect 401** — different failure mode

## Action Items
1. DeepSeek API key needs manual review/replacement at platform.deepseek.com
2. Consider adding 401 detection to watchdog (distinct from 402)
3. Free fallback chain sufficient for now — no enrichment pipeline changes needed
4. Monitor for 401→402 transition if key is fixed but balance is also negative

## Related Files
- `deepseek-negative-balance-hard-stop.md` (in ecosystem-monitoring references) — covers 402 hard stop
- This file covers 401 auth failure — different root cause, different remediation