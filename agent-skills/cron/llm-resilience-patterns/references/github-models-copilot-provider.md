# GitHub Models / Copilot Provider Auth (Hermes)

Investigated 2026-09-29 while attempting to migrate 297 kilocode cron jobs
(270 `kilo-auto/free` + 27 `nvidia/nemotron-3-ultra-550b-a55b:free`) to GitHub Models.

## Provider mapping (Hermes source, `hermes_cli/models.py`)
- `github-models` is a PROVIDER ALIAS mapped to the `copilot` provider (alias table in models.py).
- `COPILOT_BASE_URL = "https://api.githubcopilot.com"` (~line 33)
- `COPILOT_MODELS_URL = "https://api.githubcopilot.com/models"`
- `_resolve_copilot_catalog_api_key()` resolves the key in order:
  1. `COPILOT_GITHUB_TOKEN` env var
  2. `GH_TOKEN` / `GITHUB_TOKEN` env vars
  3. `gh auth token` CLI fallback (returns a `ghp_` classic PAT when `gh auth login` was used)

## Key finding: Copilot API rejects Personal Access Tokens
- `POST https://api.githubcopilot.com/chat/completions` with a `ghp_` PAT returns:
  `HTTP 400 — "checking third-party user token: bad request: Personal Access Tokens are not supported for this endpoint"`.
- The GitHub Copilot API requires a Copilot OAuth token obtained via device flow
  (the Copilot plugin / `gh copilot` flow), NOT a classic/fine-grained `ghp_` PAT.
- Therefore `gh auth token` (a `ghp_` PAT) is NOT sufficient to drive the `copilot`/`github-models` provider.

## GitHub Models inference endpoints (distinct from the Copilot API)
- Azure-backed: `https://models.inference.ai.azure.com` (OpenAI-compatible `/chat/completions`).
- Newer: `https://models.github.ai/inference`.
- Both use a GitHub PAT as a Bearer token — different auth from `api.githubcopilot.com`.
- On the Sep 29 run from K11, `models.github.ai/inference/chat/completions` returned
  `200 text/plain "OK"` (a health-check response, not real inference) and
  `models.inference.ai.azure.com` did not resolve. Treat endpoint reachability as something
  to VERIFY per-host before wiring a fleet-wide migration — do not assume either works.

## Migration decision gate (before touching jobs.json provider/model fields)
1. Confirm the target endpoint is reachable FROM THIS HOST — DNS + a real tiny completion, not `/models`.
2. Confirm the token TYPE: Copilot OAuth token (device flow) for `api.githubcopilot.com`,
   or a GitHub PAT for `models.github.ai` / `models.inference.ai.azure.com`.
3. There is no "auto/free" model on GitHub Models — `kilo-auto/free` and `nemotron-550b:free`
   have no direct equivalent; pick an explicit model ID (e.g. `gpt-4o-mini`).
