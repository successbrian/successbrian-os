# Fleet-Wide kilo-auto/free Violation — Sep 13 2026

## Discovery

All 44 agent profiles under `/home/successbrian/.hermes/profiles/` use `kilo-auto/free` as their default model. This violates Brian's model-provider-rules, which explicitly forbid kilo-auto/free and Ollama.

## Configuration Pattern

Each profile's `config.yaml` has:
```yaml
model:
  default: kilo-auto/free
  free_fallbacks:
    - nvidia/nemotron-3-super-120b-a12b:free
    - openai/step-3.7-flash:free
    - bing/ling-3.0-flash-vl:free
  provider: kilocode
fallback_providers:
- provider: kilocode
  model: kilo-auto/free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: openrouter/free
  base_url: https://kilo.ai/api/gateway
... (12 total entries)
```

## Fix Procedure

For each of the 44 profiles, rewrite `config.yaml` with:
```yaml
model:
  default: nvidia/nemotron-3-ultra-550b-a55b:free
  free_fallbacks:
    - nvidia/nemotron-3-super-120b-a12b:free
    - openai/step-3.7-flash:free
    - bing/ling-3.0-flash-vl:free
provider:
  default: hermes
  force_fallback_on_error: true
  no_model: fallback
fallback_providers:
- provider: kilocode
  model: nvidia/nemotron-3-ultra-550b-a55b:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: nvidia/nemotron-3-super-120b-a12b:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: openai/step-3.7-flash:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: bing/ling-3.0-flash-vl:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: nvidia/nemotron-3.5-lightning:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: poolside/laguna-s-2.1:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: nex-agi/nex-n2.5-pro:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: inclusionai/ling-3.0-flash-vl:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: nex-agi/nex-n2.5-mini:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: inclusionai/ling-3.0-flash-sante:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: inclusionai/ling-3.0-flash-fin:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: poolside/laguna-xs-2.1:free
  base_url: https://kilo.ai/api/gateway
```

## Critical: Direct File Write Only

`systemctl set-environment` does NOT fix this. Config values are loaded from disk at gateway startup. The only reliable enforcement is a direct file write to each profile's `config.yaml`.

## Detection Script

```python
import glob, yaml
for p in sorted(glob.glob('/home/successbrian/.hermes/profiles/*/config.yaml')):
    c = yaml.safe_load(open(p))
    m = c.get('model', {})
    f = c.get('fallback_providers')
    print(p.split('/')[-2], 'default=', m.get('default'),
          'fallback_type=', type(f).__name__,
          'fallback_len=', len(f) if isinstance(f, list) else None)
```

## Verification

After rewriting, verify with:
```bash
hermes --profile <name> fallback
```
This should print the primary model and resolved fallback entries. If it says "No fallback providers configured", the YAML is still in the wrong shape.

## Related

- `references/deepseek-balance-crisis-sep04-2026.md` — root cause of the DeepSeek 402 cascade
- `references/aug25-simultaneous-cron-quota-exhaustion.md` — why the fallback chain alone is insufficient