---
name: session-verification-patterns
title: Build ad-hoc verification scripts
description: Build self-contained verification scripts for session state
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# session-verification-patterns

Building ad-hoc verification scripts that test actual system state and exit 0/1 based on pass/fail thresholds.

## Pattern

```python
#!/usr/bin/env python3
import subprocess, json, sys, os

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)

results = []
def check(name, ok, detail=""):
    results.append((name, ok))
    print(f"{'OK' if ok else 'FAIL'} {name} {detail}")

# Each check: run a command, parse output, assert
r = run("PGPASSWORD='...' psql -h ... -c \"SELECT COUNT(*) FROM table;\"")
count = 0
for line in r.stdout.strip().split('\n'):
    if line.strip().isdigit(): count = int(line.strip()); break
check("Table has rows", count > 0, f"count={count}")

passed = sum(1 for _, ok in results if ok)
total = len(results)
print(f"\n=== VERIFICATION: {passed}/{total} PASSED ===")
sys.exit(0 if passed >= total * 0.8 else 1)
```

## Key Patterns

### Parse psql count
```python
for line in r.stdout.strip().split('\n'):
    if line.strip().isdigit(): count = int(line.strip()); break
```

### SSH check
```python
r = run("ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=no -o ServerAliveInterval=10 -o BatchMode=yes host \"command\"")
```

### JSON parse from SSH
```python
r = run("ssh host \"curl -s http://localhost:5678/api/v1/workflows/{id}\"")
try:
    data = json.loads(r.stdout)
    check("active", data.get("active") == True)
except:
    check("active", False)
```

### Clean up temp scripts
```python
os.remove(__file__)
```

### Verify DB content with INNER containment (NOT LEFT/prefix)
When verifying content fields in PostgreSQL that were updated via psql, psql table format output truncates long text at ~2000 chars. Use INNER `LIKE` or `RIGHT()` instead of `LEFT()` or prefix checks:
```python
# WRONG — content truncated at ~2000 chars, appended annotations invisible
r = run("psql -d db -c \"SELECT LEFT(content, 50) FROM table WHERE id=N;\"")

# RIGHT — INNER containment check
r = run("psql -d db -t -A -c \"SELECT COUNT(*) FROM table WHERE id=N AND content LIKE '%[RENEWED %';\"")
# Returns 1 if annotation present anywhere in content

# RIGHT — Check end of content for appended annotation
r = run("psql -d db -t -A -c \"SELECT RIGHT(content, 60) FROM table WHERE id=N;\"")
```

Key rules:
- Always use `-t -A` flags for raw output when verifying content
- Use `content LIKE '%substring%'` for INNER containment checks on long text
- Use `RIGHT(content, N)` to check for suffixes/appended annotations
- NEVER trust `LEFT(content, N)` for post-write verification of content fields

### Post-Write Verification Template
When updating DB rows (UPDATE/INSERT) in any session, verify with an ad-hoc script that:
1. Checks affected rows have correct field values (not just row count)
2. Checks content annotations/tags are actually present in the content field
3. Uses `-t -A` psql flags and INNER containment
4. Exits 0 if all checks pass, 1 otherwise

### Cron job field check

When verifying cron job configuration, fields like Name and Script are on separate lines. Use `grep -A 5 <name>` to capture the full entry:

```python
s = run("hermes cron list 2>/dev/null | grep -A 5 content-pipeline | grep -q content_pipeline.py && echo OK")
```

NOT `grep content-pipeline | grep -q content_pipeline.py` which fails because Name and Script are on different lines.

### File Write Verification (CRITICAL)
After ANY file write (`write_file`, cron logging, config changes), ALWAYS verify by re-reading the file. `write_file` with `mode='append'` can silently OVERWRITE the entire file instead of appending — never trust it. Read-back verification is the only safe pattern. Use `scripts/verify_file_write.py` for automated file-write verification:
```bash
python3 scripts/verify_file_write.py /path/to/file "expected substring" [min_lines]
```

### Verification Evidence
All checks should produce real command output. Use `verification_evidence` pattern: pass/fail, kind=ad-hoc, scope=targeted, canonical_command=<the script name>.

### Ecosystem Assessment Verification Example
When running the 6-question ecosystem assessment, verify with ad-hoc SQL probes:

```python
# 1. Assessment in second_brain
run("SELECT count(*) FROM public.second_brain WHERE topic='daily-assessment-2026-09-20';")
# → expect 1

# 2. Assessment has critical findings (use INNER containment)
run("SELECT count(*) FROM public.second_brain WHERE topic='daily-assessment-2026-09-20' AND content LIKE '%Revenue CRITICAL%' AND content LIKE '%A2A Hub DOWN%';")
# → expect 1

# 3. Action items written this session
run("SELECT count(*) FROM public.action_items WHERE id IN (193,194,195,196,197,198,199);")
# → expect 7

# 4. All items have worker_type
run("SELECT count(*) FROM public.action_items WHERE id IN (193,194,195,196,197,198,199) AND worker_type IS NOT NULL;")
# → expect 7

# 5. Critical KB to all
run("SELECT count(*) FROM public.knowledge_bridge WHERE target='all' AND source='altair' AND message LIKE '%Revenue pipeline DEAD%' AND created_at > NOW() - INTERVAL '3 hours';")
# → expect 2

# 6. Agent dream with critical findings
run("SELECT count(*) FROM public.agent_dreams WHERE created_at > NOW() - INTERVAL '3 hours' AND content LIKE '%Revenue pipeline dead%';")
# → expect 1
```

After verification passes, clean temporary workspace SQL scripts:
```bash
rm /home/successbrian/workspace/*.sql /home/successbrian/workspace/*.py
```
Leaving them creates false unverified signals in future verification passes.
