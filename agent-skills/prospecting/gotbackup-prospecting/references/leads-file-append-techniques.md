# Leads File Append Techniques

The leads file at `/home/successbrian/gotbackup-agent-output/leads-found.md` accumulates over many cycles (6,000+ lines, 1.3MB). The `gotbackup-leads-file-safety` skill mandates NEVER using `write_file()` — only append.

## Technique 1: Python append via execute_code (RECOMMENDED)

Terminal heredoc (`cat >> file << 'EOF'`) can fail with false-positive backgrounding detection. Python's `open(..., "a")` via `execute_code` is the most reliable approach:

```python
from hermes_tools import terminal

new_content = """
...markdown content for the cycle...
"""

with open("/home/successbrian/gotbackup-agent-output/leads-found.md", "a") as f:
    f.write(new_content)

# Verify
result = terminal("wc -l /home/successbrian/gotbackup-agent-output/leads-found.md")
print(result.get("output", ""))
```

## Technique 2: Terminal heredoc (FALLBACK — may fail)

```bash
cat >> /home/successbrian/gotbackup-agent-output/leads-found.md << 'ENDOFCYCLE'
...content...
ENDOFCYCLE
```

**PITFALL:** Can trigger false-positive backgrounding detection (`Foreground command uses '&' backgrounding`). If it fails, fall back to Technique 1.

## Technique 3: patch() for header/footer updates

Use `patch()` for targeted replacements — updating the header stats, version numbers, cycle counts:

```
patch(
    path="/home/successbrian/gotbackup-agent-output/leads-found.md",
    old_string="> **Last updated:** 2026-08-11 — Altair Heartbeat Cycle #310...",
    new_string="> **Last updated:** 2026-08-11 — Altair Heartbeat Cycle #311..."
)
```

## NEVER: write_file()

`write_file()` OVERWRITES the entire file. A partial read followed by `write_file` will destroy all previous cycles' data. This file represents irrecoverable work across hundreds of cycles.
