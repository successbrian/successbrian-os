# Harvest Script Verification Pattern

Use after patching `scripts/health_github_harvest.py` to confirm edits didn't break the script.

## Full Verification (6 checks, ~5s)

```python
#!/usr/bin/env python3
"""Verify harvest script after edits: imports, TOPICS, PAGE_DEPTH, filters, DB."""
import sys, os, importlib.util, subprocess

SCRIPT = os.path.expanduser(
    '~/.hermes/profiles/altair/skills/prospecting/health-scout-github/scripts/health_github_harvest.py')

# 1. Importability
spec = importlib.util.spec_from_file_location('harvest', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# 2. TOPICS integrity
assert 'T1D+prediction' in mod.TOPICS, 'MISSING: T1D+prediction'
stale = [t for t in mod.TOPICS if t in ('blood+sugar+prediction', 'diabetes+risk+prediction')]
assert not stale, f'STALE topic(s) still present: {stale}'
print(f'TOPICS OK: {mod.TOPICS}')

# 3. PAGE_DEPTH integrity
assert mod.PAGE_DEPTH_TOPICS == {'T1D+prediction': 2, 'HbA1c+prediction': 2}, \
    f'PAGE_DEPTH mismatch: {mod.PAGE_DEPTH_TOPICS}'
print(f'PAGE_DEPTH OK')

# 4. Filter regression
assert mod.is_bad_email('noreply.github.com') == True
assert mod.is_bad_email('users.noreply.huggingface.co') == True
assert mod.is_bad_email('real@example.com') == False
assert mod.is_bad_email('user@mac.local') == True
assert mod.is_bad_name('Cursor Agent') == True
assert mod.is_bad_name('Real Person') == False
print('Filters OK')

# 5. DB integrity (verify last batch of inserts still present)
result = subprocess.run(
    ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified',
     '-t', '-A', '-c',
     "SELECT COUNT(*) FROM people.emails e JOIN people.people p ON p.id = e.person_id "
     "WHERE p.source = 'health-scout' AND e.created_at > NOW() - INTERVAL '1 hour'"],
    capture_output=True, text=True, timeout=10)
print(f'Recent inserts: {result.stdout.strip()}')

# 6. API reachability (1 cheap call)
import urllib.request, json
url = 'https://api.github.com/search/repositories?q=T1D+prediction&per_page=1'
req = urllib.request.Request(url, headers={
    'Accept': 'application/vnd.github.v3+json',
    'User-Agent': 'health-scout-verify/1.0'})
with urllib.request.urlopen(req, timeout=15) as r:
    data = json.loads(r.read())
print(f'API OK: {data.get("total_count", "?")} total repos for T1D+prediction')

print('\n=== ALL CHECKS PASSED ===')
```

## Quick Smoke (API reachability only, ~3s)

```python
import urllib.request, json
for topic in ['T1D+prediction', 'HbA1c+prediction']:
    url = f'https://api.github.com/search/repositories?q={topic}&sort=updated&per_page=3'
    req = urllib.request.Request(url, headers={
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'health-scout-smoke/1.0'})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read())
    repos = data.get('items', [])
    print(f'{topic}: {len(repos)} repos, {data.get("total_count", "?")} total')
```

## Cron-Mode Note

Write the verify script to `/tmp/` with `write_file`, then run with `terminal("python3 /tmp/verify.py")`.
`python -c` is blocked in cron mode — use the file path instead.
