# LLM Failure Auto-Fix YAML Bug — Sep 3 2026

## Bug

`llm_failure_auto_fixer.py` imports `hermes_tools` which does NOT exist in the hermes-agent venv. Scripts must use only stdlib + venv packages.

`llm_failure_auto_fixer_simple.py` uses string/line manipulation to insert fallback providers into `config.yaml`, which corrupts YAML structure — creates bare `model:` keys outside list items.

## Symptoms

```
Failed to parse /home/successbrian/.hermes/profiles/altair/config.yaml: 
while parsing a block collection
  in ".../config.yaml", line 10, column 3
did not find expected '-' indicator
  in ".../config.yaml", line 22, column 3
Falling back to default config — every user override (auxiliary providers, 
fallback chain, model settings) is being IGNORED.
```

Cron ticker exits immediately with "Cron ticker stopped".

## Correct Pattern

```python
import yaml, shutil

config_path = '/home/successbrian/.hermes/profiles/altair/config.yaml'
shutil.copy2(config_path, f'{config_path}.backup.{int(time.time())}')

with open(config_path) as f:
    config = yaml.safe_load(f)

config['fallback_providers'] = [
    {'provider': 'kilocode', 'model': 'kilo-auto/free', 'base_url': 'https://api.kilo.ai/api/gateway'},
    {'provider': 'kilocode', 'model': 'nvidia/nemotron-3-ultra:free', 'base_url': 'https://api.kilo.ai/api/gateway'},
    # ...
]

with open(config_path, 'w') as f:
    yaml.dump(config, f, default_flow_style=False, sort_keys=False)

# Verify
import yaml; yaml.safe_load(open(config_path))
```

## References

- Skill: `llm-failure-auto-fixer`
- Skill: `llm-failure-fixer`
