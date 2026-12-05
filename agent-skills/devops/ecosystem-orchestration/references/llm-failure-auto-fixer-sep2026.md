# LLM Failure Auto-Fixer — Sep 2026 Findings

## DeepSeek Auth Failure Detection and Mitigation

### Detection Pattern
- **Source**: `deepseek_balance_monitor.py` (Task #171) running every 4h via cron
- **Live API confirmation**: `curl -s -m 10 -H "Authorization: Bearer sk-276ed97" "https://api.deepseek.com/user/balance"` returns `{"error":{"message":"Authentication Fails, Your api key: ****ed97 is invalid"}}`
- **Failure timeline**: Invalid since **Sep 2, 15:25 CDT**; balance cascaded from $6.07 (warn) → $-0.35 (critical) over 3 days
- **Fleet impact**: All SBOS fleet shares ONE DeepSeek API key (`sk-276ed97`); when balance < $3, every DeepSeek cron returns HTTP 402 in lockstep
- **Balance thresholds** (env-overridable): warn < $10, critical < $5, kill-switch < $3

### Mitigation — Kilocode Fallback (Automatic)
- **Since**: Sep 4, 04:17 CDT
- **Mechanism**: When DeepSeek auth fails, system automatically switches to `kilo-auto/free` via kilocode gateway (port 11436)
- **Verification**: `POST /api/generate` with `kilo-auto/free` returns expected response (`GATEWAY_OK`)
- **Status**: All 28 Hermes profiles already have `kilo-auto/free` + `kilocode` in fallback_providers
- **Previously stale**: altair profile had only 4-model chain; `free_fallback_refresh.py` updated to 7-model chain matching `PREFERRED_ORDER`

### Kilo-Gateway Restart (Service Health)
- **Trigger**: Stalled enrichment pipelines + blog-lead-scout 601s timeout + general-scout RuntimeError
- **Action**: Kill stale PID (e.g., 63389, 3+ day uptime), restart fresh instance (PID 21334 on port 11436)
- **Verification**: `curl -s -m 15 -X POST http://127.0.0.1:11436/api/generate -H "Content-Type: application/json" -d '{"model":"kilo-auto/free","prompt":"Hello — respond with exactly: GATEWAY_OK","stream":false}'` returns `GATEWAY_OK`
- **Note**: systemctl restart may timeout; direct process kill + restart recommended

### Config Drift Detection (Zero Drift — All Profiles Current)
- **Check**: model_snapshot, provider_snapshot, last_error for deepseek/minimax/config drifted across ALL 28 Hermes profile cron jobs
- **Result**: Zero drifted jobs found — all jobs already pinned to `kilo-auto/free` + `kilocode`
- **No pinning needed**: Unlike the Aug 30 2026 research-cron pattern (jobs unpinned → "config drifted" errors), Sep 2026 fleet is already consistent

### Free Model Scout Activity
- **Source**: `free_model_scout.py` running every 30 min via cron
- **Succeeded**: openrouter, huggingface, hackernews (3/5 sources)
- **Blocked expected**: reddit (datacenter IP 403)
- **Latest discoveries** (written to `ecosystem_central.public.free_model_offers`):
  - `inclusionai/ling-3.0-flash-sante:free` (pushed to knowledge_bridge Sep 4 14:00)
  - `poolside/laguna-s-2.1:free`, `minimax/minimax-m3:free`, `minimax/minimax-m2.7:free`, `cohere/north-mini-code:free`
- **Chain rank** (from `PREFERRED_ORDER`, updated Sep 4):
  1. nvidia/nemotron-3-ultra-550b-a55b:free
  2. nvidia/nemotron-3-super-120b-a12b:free
  3. nvidia/nemotron-3.5-lightning:free
  4. stepfun/step-3.7-flash:free
  5. poolside/laguna-s-2.1:free
  6. minimax/minimax-m3:free
  7. minimax/minimax-m2.7:free
  8. cohere/north-mini-code:free

### Kilo-Gateway Health (Post-Restart)
- **Service**: kilo-gateway.service on K11-Alpha, port 11436
- **Protocol**: Ollama-compatible API (POST /api/generate only; GET /health returns 501 Unsupported)
- **Health check**: POST with `kilo-auto/free` model produces expected completion
- **Stale process**: PID 63389 (3+ days uptime) → killed via SIGTERM, fresh PID 21334

### Manual DeepSeek Re-Auth (Human-Required)
- ** Standing order**: DeepSeek API key belongs to `InstantlyClaw.com` account, NOT Brian's
- **Action needed**: Manual re-auth at `platform.deepseek.com/account` (CloudFront blocks automated top-up checks)
- **Burn rate**: ~$7.5/hr when active; system switched to kilocode fallbacks at -$0.35 balance
- **Cron check**: `deepseek-balance-monitor` runs every 4h; already detecting and reporting the cascade

### Integration with Ecosystem Orchestration
- **Related skill**: `devops/ecosystem-orchestration` — already covers FreeLLMRouter fallback chains, production-based monitoring (2-hr SLA), and SBOS health checks
- **This mitigation** addresses the "ticker alive, jobs dead" pattern: kilo-gateway restart + config.yaml update + profile verification
- **Related reference**: `references/cron-freeze-recovery.md` — config freeze recovery pattern (fallback_providers fix + orphan cleanup)
- **Alert target**: `altair.knowledge_bridge` with `target='all'` + `target='meghan-alpha'` (CEO notification per "Always Tell Meghan" principle)