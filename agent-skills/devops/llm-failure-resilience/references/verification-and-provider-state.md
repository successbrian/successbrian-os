# Sep 10, 2026: verified LLM fallback state

This is a session snapshot, not a permanent provider guarantee. Re-probe on every run.

## Observed state

- DeepSeek live auth/balance check passed at approximately $41.6; the valid global credential was retained and `deepseek/deepseek-v4-pro` remained primary.
- 44 profile `config.yaml` files were present.
- The canonical refresher discovered 17 Kilo free text models and wrote a 13-entry chain: Ollama `qwen2.5:7b` first, then live health-ranked Kilo models.
- The Groq completion probe was unavailable during this run, so the refresher omitted it based on live evidence; do not treat that observation as a permanent rule.
- Cron scan checked 597 jobs: 0 active drift and 0 unpinned stale jobs.
- Ollama content, Kilo catalog, cron ticker, `deepseek_balance_monitor.py`, and `verify_deepseek_and_finalize.py` all passed.

## Reusable verification checklist

1. Refresh the canonical catalog with `python3 /home/successbrian/scripts/free_fallback_refresh.py --health` when provider research is required.
2. Run `python3 /home/successbrian/scripts/llm_failure_auto_fixer.py`.
3. Create a focused verifier with `tempfile.NamedTemporaryFile(prefix='hermes-verify-', dir='/tmp', delete=False)`.
4. Compile every changed script, exercise live probes, exercise the fallback builder, inspect deployed config state, scan cron drift, run both monitor scripts, and call the auto-fixer verification protocol.
5. Require exit code 0 and expected status text, then delete the temporary file in a `finally` block.
6. Report the result as **ad-hoc verification**, not a canonical test-suite result.

## Pitfalls

- Do not trust historical claims that DeepSeek is fully deprovisioned. Live auth and balance state wins.
- Do not require zero `deepseek` text in every config when a valid key is present. Require a valid primary route, no DeepSeek fallback entries, and no empty/placeholder credentials.
- Do not hardcode retired MiniMax-free IDs. Read the shared catalog produced by the refresher.
- Ollama can be slow on cold start. Probe with retries and require non-empty response content.
- Historical cron snapshots can be red herrings. Count active provider/model drift, explicit `config drifted` errors, and unpinned stale jobs; report `total_checked`.
