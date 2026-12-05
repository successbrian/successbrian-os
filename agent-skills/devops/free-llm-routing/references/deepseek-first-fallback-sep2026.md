# Common Fleet Fallback — DeepSeek → Groq → Kilo (Sep 9 2026)

Brian's standing order, implemented 2026-09-09 and wired fleet-wide:

> All systems use a common fallback. DeepSeek API first (if available), then
> Groq free models, then Kilo Code free models. The system doing this updates
> the Kilo free model list daily and resets it best-first.

## Canonical implementation

`/home/successbrian/scripts/free_fallback_refresh.py` (rewritten 2026-09-09) is
the single source of truth for the shared chain. **Standing rule (confirmed
2026-09-12): funded DeepSeek → primary, always.** Cadence:

- `*/30 * * * *` — lightweight refresh (no `--health`): polls DeepSeek balance,
  flips primary to `deepseek-v4-pro` within ~30 min of funding becoming
  available (or demotes to Kilo within ~30 min of it going negative/< $3), and
  re-ranks the Kilo free list by context window. Idempotent (noop when unchanged).
- `7 4 * * *` — daily `--health` pass: deep live-probes each Kilo model and
  ranks by actual responsiveness.

It:

1. Polls `GET https://api.deepseek.com/user/balance` to gate DeepSeek.
2. Sets PRIMARY `model.provider=deepseek` / `model.default=deepseek-v4-pro`.
3. Builds `fallback_providers` = Groq free → Kilo free (best-first).
4. Demotes primary to `kilocode/kilo-auto/free` when DeepSeek is unavailable
   or balance < $3 (mirrors `deepseek_balance_monitor.py` Task #171).
5. Fetches the LIVE Kilo catalog (`https://kilo.ai/api/gateway/models`), filters
   to free text models, ranks best-first, and rewrites every profile's
   `fallback_providers` idempotently (timestamped backup + YAML validation).

Result: 44 profiles rewritten, 0 errors, idempotent (second run = noop).

## Provider facts (verified live 2026-09-09)

### DeepSeek — AVAILABLE (this is the working primary)
- `GET /user/balance` → `{"is_available": true, "balance_infos": [{"currency":
  "USD", "total_balance": "72.41", "granted_balance": "0.00",
  "topped_up_balance": "72.41"}]}`.
- This is the availability gate. The DASHBOARD (platform.deepseek.com) is
  CloudFront-blocked for automation, but the API balance endpoint is NOT.
- Models (live): `deepseek-v4-flash`, `deepseek-v4-pro`,
  `deepseek-v4-flash-vision-exp`. Use `deepseek-v4-pro` as primary.

### Groq — models retired + Cloudflare 403 1010 (effectively down from K11)
- `llama-3.3-70b-versatile` and `mixtral-8x7b` are GONE from the live catalog.
- Current text models (14-model catalog, `/v1/models` returns HTTP 200):
  `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`,
  `qwen/qwen3.6-27b`, `allam-2-7b`, `groq/compound`, `groq/compound-mini`
  (plus whisper=audio, prompt-guard/safeguard=guardrails, orpheus=TTS).
- **403 error code 1010 is NOT an invalid key.** The GROQ_API_KEY is valid
  (`/v1/models` = 200), but `/v1/chat/completions` from K11-Alpha's datacenter
  IP returns `HTTP 403 error code: 1010` — a Cloudflare browser-signature ban
  on the completion endpoint only. Diagnostic: models list succeeds while every
  completion 403s → network-edge IP block, NOT a dead key. Do NOT rotate the
  key. Until Groq unblocks the K11 IP, the Groq tier is dead weight and the
  effective chain is DeepSeek → Kilo.

### Kilo Code free — 19 isFree (17 literal `:free` + 2 routers)
- MiniMax free RETIRED: `minimax/minimax-m3:free` and
  `minimax/minimax-m2.7:free` are absent from the catalog (HTTP 404 on chat).
  Only their non-free base IDs remain. Remove from any chain.
- Zero Gemini free models (0 `isFree: true` with `gemini`).
- Free routers: `kilo-auto/free`, `openrouter/free`.
- 17 literal `:free` text models, e.g. `nvidia/nemotron-3-ultra-550b-a55b:free`
  (1M ctx), `thinkingmachines/inkling:free` (1M), `nvidia/nemotron-3.5-lightning:free`
  (1M), `nvidia/nemotron-3-super-120b-a12b:free`, `nex-agi/nex-n2.5-pro:free`,
  `nex-agi/nex-n2.5-mini:free`, `poolside/laguna-s-2.1:free`,
  `poolside/laguna-xs-2.1:free`, `stepfun/step-3.7-flash:free`,
  `inclusionai/ling-3.0-flash-sante:free`, `inclusionai/ling-3.0-flash-fin:free`,
  `cohere/north-mini-code:free`, `liquid/lfm-2.5-2.6b:free`,
  `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`,
  `nvidia/nemotron-3.5-content-safety:free` (excluded from chain — safety model),
  `dots-studio/dots-3-note-preview:free` (excluded — note/audio).
- Best-first ranking in the refresher: routers first (`kilo-auto/free` then
  `openrouter/free`), then concrete by context window descending, capped at
  `MAX_KILO` (10 concrete). Gemini, MiniMax, content-safety, note-preview,
  audio/tts/whisper/guard models are all filtered out.

## Pitfall: same-provider fallback is a fake fallback

If every `fallback_providers` entry uses the same `provider` (e.g. all
`kilocode`), a missing/empty key for that provider fails every entry
identically. The chain must span providers — DeepSeek (primary) → Groq → Kilo —
so one provider's outage degrades to the next, not to a dead cron.

## Verification pattern

Ad-hoc verifier under `/tmp/hermes-verify-*.py` (import the module via
`importlib.util.spec_from_file_location`, stub the network fetch with a fixed
model list, exercise filter/rank/build/primary-demotion/idempotency/hidden-dir
exclusion, then `rm` it). Use `--dry-run` on the refresher to preview the chain
before touching 44 profile configs; always re-run once to confirm `noop`.
