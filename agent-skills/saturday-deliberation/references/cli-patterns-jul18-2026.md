# Critical Hermes CLI Patterns (Discovered Jul 18, 2026)

## `hermes auth list` — No JSON Support

```bash
hermes auth list --profile altair --json  # EXIT 2, fails
hermes auth list --profile altair         # EXIT 0, plain text
```

**Output format (plain text):**
```
custom:deepseek (1 credentials):
  deepseek-chat: exhausted
openrouter (1 credentials):
  google/gemini-2.5-flash: available
```

The `provider_fallback.py` module parses this format and tracks `ProviderStatus.EXHAUSTED` / `HEALTHY` / `UNKNOWN` / `RATE_LIMITED` per provider.

---

## Hermes Oneshot (`-z`) Command Structure

**CORRECT (works):**
```bash
hermes --profile altair --provider kilocode -m "nvidia/nemotron-3-ultra-550b-a55b:free" --system "You are Altair" -z "Say hi"
```

**WRONG (exit 2 "usage: hermes..."):**
```bash
hermes --profile altair --provider kilocode -m "model" -z --system "prompt" "message"
```

**Rules:**
1. `-z` MUST be the LAST flag
2. Prompt MUST immediately follow `-z` with no intervening flags
3. `--system` (if used) goes BEFORE `-z`
4. `-m` (model) goes before `--provider`

---

## Provider Names (Corrected)

| What we called it | Actual provider name for `--provider` |
|-------------------|----------------------------------------|
| "kilo"            | `kilocode` |
| "deepseek"        | `custom:deepseek` (from auth list) |
| "openrouter"      | `openrouter` |

The provider names in `provider_fallback.py` `PROVIDER_CHAIN` were corrected from "kilo" to "kilocode" for the KiloCode models.

---

## Verified Working Providers (Jul 18, 2026)

```bash
# WORKS - KiloCode Nemotron free
hermes --profile altair --provider kilocode -m "nvidia/nemotron-3-ultra-550b-a55b:free" -z "Say hi"

# WORKS - KiloCode Laguna/Poolside free
hermes --profile altair --provider kilocode -m "poolside/laguna-m.1:free" -z "Say hi"

# FAILS - DeepSeek exhausted
hermes --profile altair --provider custom:deepseek -m "deepseek-chat" -z "Say hi"
# Error: "hermes -z: no final response was produced; treating the run as failed."
```

---

## Cron Management: Use `hermes cron` (not `cronjob` binary)

```bash
# List cron jobs
hermes cron list

# Remove stale cron by ID
hermes cron remove <job_id>

# Create cron (every 2h, no agent, runs script)
hermes cron create "every 2h" --name "saturday-deliberation-gate" --script "saturday_gate.py" --workdir "/home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation" --profile "altair" --no-agent
```

The `cronjob` CLI binary does NOT exist — use `hermes cron` subcommand instead.