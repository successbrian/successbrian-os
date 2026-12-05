# Subprocess Empty Output Issue (July 13, 2026)

## Symptom
`hermes --profile <non-altair> --provider deepseek -m deepseek-chat -z "<contextual prompt>"` returns empty stdout for any prompt longer than ~2 words.

## Tested Profiles
- `lyra` — empty output
- `oliabo-lead` — empty output
- `real-estate-lead` — empty output

## Works Fine
- `hermes --profile <same> --provider deepseek -m deepseek-chat -z "Say OK"` → returns `"OK"`
- `hermes --profile altair --provider deepseek -m deepseek-chat -z "<any prompt>"` works normally

## Impact
The `run_all_deliberation.py` subprocess approach can never collect multi-agent opinions via CLI. This is distinct from the timeout problem documented in the skill's pitfalls — even with adequate time (30s), output is empty.

## Root Cause Suspected (not confirmed)
- Provider config mismatch in non-altair profiles (different model name, different key, different endpoint)
- Missing skill context — these profiles may not have enough skill/context loaded to process domain prompts
- System prompt override causing silent refusal
- The `.hermes/profiles/<agent>/config.yaml` may have a different `default_model` or `provider` setting

## Workaround
Run deliberation INSIDE the Altair session. Altair has enough domain context to reason from each agent's perspective. Then bridge to `for_gamma.json` for cross-node input from Meghan's team.

## To Fix
1. Compare `~/.hermes/profiles/altair/config.yaml` with `~/.hermes/profiles/lyra/config.yaml` — look for provider, model, context-length differences
2. Test with verbose flag: `hermes --profile lyra -v -z "test"` to see if there's a startup error
3. Check if the profile has skills loaded that cause silent conflict
