# Model Health Check — Daily Operations (Aug 30, 2026)

## Overview
Every session: check available free models before delegating work.

## Quick Check
```bash
python3 -c "import json; d=json.load(open('/home/agents/workspace/config/model-health.json')); ok=[r for r in d['results'] if r['status']=='OK']; print('OK:', [(r['model'].split('/')[-1], str(r['latency_ms'])+'ms') for r in sorted(ok, key=lambda x:x['latency_ms'])])"
```

## Script
`/home/agents/workspace/scripts/model-health-check.py`

Tests 15 free KiloCode models, 4 status types:
- `OK` — responding normally
- `BAD_RESPONSE` — error in response format
- `RATE_LIMITED` — daily limit hit (inkling resets at midnight CT)
- `TIMEOUT` — >25s response time
- `ERROR` — HTTP error code
- `EXCEPTION` — connection/parse failure

## Current Health (Aug 30, 2026 — 6am CT)
```
KiloCode widespread outage: 0-2/15 models OK
OK: m3 (minimax-m3:free), nano-omni-30b (nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free)

BAD: ultra (timeout), super (overloaded), inkling (rate limited), step-3.7-flash (503), many ERROR/EXCEPTION
```

## Routing Rules
```
Complex reasoning / strategy / architecture
  → ultra if OK → m3 if OK → inkling if OK → super if OK

Bulk / fast / scraping / extraction
  → m3 if OK (1M ctx, fast)
  → m2.7 if OK
  → nano-omni-30b if OK

Coding / debug
  → m3 if OK
  → north-mini-code if OK

All models down:
  → local Ollama (PENNY): curl -s http://localhost:11434/v1/chat/completions -d '{"model":"qwen2.5:7b","messages":[{"role":"user","content":"..."}]}'
  → Flag to Brian
```

## Key Finding This Session
KILOCODE_API_KEY not in shell env — script reads from Hermes config.yaml:
```python
def get_kilocode_key():
    cfg = yaml.safe_load(open(os.path.expanduser('~/.hermes/profiles/altair/config.yaml')))
    return cfg.get('model', {}).get('api_key', '')
```

## Cron
Job ID: `694aca41f472` — every 6hrs (00:00, 06:00, 12:00, 18:00 CT)
Output: `/home/agents/workspace/config/model-health.json`
Delivery: all channels + AnythingLLM workspace #14
