# Model Override Pattern for Huddles

## When to use

- Default provider/model hits a quota wall.
- You need deterministic free-model fallback for deliberation.
- You need the same override to stick across multiple subprocess invocations.

## Preferred backup model

- Model: `kilo-auto/free`
- Provider: `kilocode`

## Implementation rule for `run_agent_turn()`

Apply the override in BOTH prompt branches:

1. **Normal prompt branch** — pass `--provider kilocode -m kilo-auto/free` on the command line.
2. **Large prompt branch** — when the prompt is written to a temp file and the query becomes “read this file”, ALSO pass the same `--provider kilocode -m kilo-auto/free` flags on the subprocess command. Hermes can still normalize back to another provider/model unless both branches are patched.

## Verification

After a huddle run, inspect `ecosystem_central.public.huddle_messages`:

- If `round_num=2+` content contains `Normalized model 'deepseek/deepseek-v4-pro'` or `No API key found for provider 'openrouter'`, the override did not stick.
- If content contains reasoning/decisions, the override worked.

## Notes

- CLI-only smoke tests are not sufficient. The failure mode here was subprocess-level normalization, not shell syntax.
- If KiloCode is unavailable, fall back to `stepfun/step-3.7-flash:free` via the same provider override pattern.
