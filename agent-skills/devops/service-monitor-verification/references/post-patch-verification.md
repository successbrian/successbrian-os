# Post-Patch Verification for Service Monitor Scripts

Use this pattern after adding, removing, or renaming entries in a service monitor script's `SERVICES` list. Goes beyond `scripts/verify-service-list.py` (which only checks service list coverage against systemd units).

## Why Not Just verify-service-list.py?

`verify-service-list.py` checks: syntax, service presence, phantom entries, count, core services. But after patching a monitor, you also need to verify:

- **No duplicates** — a copy-paste error adds the same service twice, both claims "monitored" but neither fires correctly
- **Service ordering** — entries must remain in logical sequence (numeric @1→@N before other service types). Misordered lists indicate the edit may have been sloppy and missed other entries
- **Execution viability** — the script must actually run cleanly with the patched list, not just parse as valid Python

## Verification Commands

```bash
SCRIPT="/path/to/monitor_script.py"

# 1. Syntax
python3 -c "import ast; ast.parse(open('$SCRIPT').read()); print('syntax OK')"

# 2. Check for duplicates in SERVICES list
python3 -c "
import ast, sys
with open('$SCRIPT') as f: tree = ast.parse(f.read())
services = []
for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name) and t.id == 'SERVICES' and isinstance(node.value, ast.List):
                services = [e.value for e in node.value.elts if isinstance(e, ast.Constant)]
print(f'Total: {len(services)}, Unique: {len(set(services))}')
if len(services) != len(set(services)):
    from collections import Counter
    dups = [s for s,c in Counter(services).items() if c > 1]
    print(f'DUPLICATES: {dups}')
    sys.exit(1)
"

# 3. Verify expected entries present + preserved
python3 -c "
import ast
with open('$SCRIPT') as f: tree = ast.parse(f.read())
services = []
for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name) and t.id == 'SERVICES' and isinstance(node.value, ast.List):
                services = [e.value for e in node.value.elts if isinstance(e, ast.Constant)]
expected_new = ['verified-msv-scraper@11.service', 'verified-msv-scraper@12.service']
expected_old = ['verified-msv-scraper@1.service', 'verified-msv-scraper@10.service']
all_present = all(s in services for s in expected_new + expected_old)
print(f'New: {all(s in services for s in expected_new)}')
print(f'Old preserved: {all(s in services for s in expected_old)}')
print(f'Total: {len(services)}')
print('ALL PRESENT' if all_present else 'MISSING ENTRIES')
"

# 4. Execution test (runs --once, completes without error)
python3 "$SCRIPT" --once 2>&1 | tail -3
```

## Post-Verification Actions

1. If all checks pass → the patch is clean; proceed to re-enable the 5-minute timer if it was stopped for patching
2. If execution test fails → do NOT assume the script is fixed; check for missing imports, wrong paths, or DB connection issues introduced by the edit
3. Always confirm timer is active after patching: `sudo systemctl is-active <monitor>.timer`
