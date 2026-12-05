# Sep 4, 2026 — LLM Failure Auto-Fixer Cron Run

**Trigger**: DeepSeek API key invalid (`Authentication Fails, Your api key: ****ed97 is invalid`)

## Detection Commands

```bash
# 1. Test DeepSeek API key validity
curl -s "https://api.deepseek.com/v1/models" -H "Authorization: Bearer $DEEPSEEK_API_KEY"
# Expected failure: {"error":{"message":"Authentication Fails..."}}

# 2. Test KiloCode gateway (no key needed)
curl -s "https://kilo.ai/api/gateway/v1/models"
# Expected: HTTP 200 with model list (OpenAI-compatible JSON)

# 3. Verify active inference (not just models endpoint)
python3 -c "
import urllib.request, json
payload = {'model': 'kilo-auto/free', 'messages': [{'role': 'user', 'content': 'Hello'}], 'max_tokens': 10}
req = urllib.request.Request('https://kilo.ai/api/gateway/v1/chat/completions',
    data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json', 'Authorization': 'Bearer sk-test'})
resp = urllib.request.urlopen(req, timeout=30)
print(f'HTTP {resp.status}', json.loads(resp.read())['choices'][0]['message']['content'])
"
```

## Fleet-Wide Verification

```bash
# Verify all profiles: no deepseek refs, no old API URL
python3 -c "
import glob, os
profile_dir = '/home/successbrian/.hermes/profiles'
for pdir in sorted(glob.glob(f'{profile_dir}/*/')):
    cfg = os.path.join(pdir, 'config.yaml')
    content = open(cfg).read()
    if 'deepseek' in content.lower() or 'api.kilo.ai' in content:
        print(f'PROBLEM: {os.path.basename(pdir)}')
print('Scan complete')
"

# Verify free_fallback_refresh.py (fleet-wide config sync)
python3 /home/successbrian/scripts/free_fallback_refresh.py
# Output: [done] updated=N noop=28 error=0

# Run balance monitor (checks Ollama + logs status)
bash /home/successbrian/.hermes/profiles/altair/scripts/monitoring/deepseek-balance-monitor.sh
```

## Cron Job Snapshot vs Active Config

```bash
# Check active provider (not snapshot)
python3 -c "
import json
with open('~/.hermes/profiles/altair/cron/jobs.json') as f:
    for job in json.load(f).get('jobs', []):
        if 'deepseek' in json.dumps(job).lower():
            print(f'id={job.get(\"id\")} provider={job.get(\"provider\")} model={job.get(\"model\")} snapshot={job.get(\"provider_snapshot\",\"none\")}')
"
```

Key: if `provider=kilocode` but `provider_snapshot=deepseek` → safely auto-migrated by drift protection.

## Sep 4 Run Results

| Check | Result |
|-------|--------|
| DeepSeek API | X Invalid key (auth error) |
| KiloCode gateway /v1/models | OK HTTP 200 |
| KiloCode gateway inference | OK HTTP 200, 23 tokens, no key |
| free_fallback_refresh.py | OK 28 profiles, 1 updated (altair), 27 noop |
| Config deepseek refs | OK 0 (all 28 profiles clean) |
| Config api.kilo.ai refs | OK 0 |
| Cron active deepseek providers | OK 0 (all migrated to kilocode) |
| Cron ticker | OK Running (PID 4965/5847) |
| Balance monitor | OK (9 Ollama models, fallback #1 active) |
| real-estate-lead cleanup | OK Removed stale deepseek custom_provider |

## Scripts (dual architecture)

| Script | Execution Context | Status Sep 4 |
|--------|-------------------|--------------|
| llm_failure_auto_fixer.py | Hermes runtime only (imports hermes_tools) | FAIL ModuleNotFoundError standalone |
| llm_failure_auto_fixer_simple.py | Standalone/cron (subprocess + urllib only) | OK Ran successfully |
| free_fallback_refresh.py | Standalone/cron (fleet-wide) | OK Ran successfully |

Key lesson: The simple script rewrites the single-profile config.yaml and restarts the cron ticker. The free_fallback_refresh.py script handles fleet-wide profile sync. Both are needed for full coverage.
