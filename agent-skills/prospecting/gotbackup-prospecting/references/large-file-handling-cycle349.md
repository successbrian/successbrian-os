# Large File Handling for leads-found.md (Discovered Cycle #349)

## Problem

The `leads-found.md` file has grown to 9,000+ lines / 1.6MB (1,686 leads). Hermes tools fail silently on files this large:

| Tool | Behavior | Error Message |
|------|----------|---------------|
| `read_file` | Returns "File not found" | Misleading — file EXISTS but is too large |
| `write_file` | Times out or truncates | No clear error, file corruption risk |
| `patch` | May succeed on small changes | Unreliable for multi-KB patches |

## Solution: terminal-based operations

All file operations on leads-found.md MUST use `terminal` commands:

```bash
# READ the header
head -5 /home/successbrian/gotbackup-agent-output/leads-found.md

# READ the latest entries
tail -30 /home/successbrian/gotbackup-agent-output/leads-found.md

# CROSS-REFERENCE candidates
grep -ci "Candidate Name" /home/successbrian/gotbackup-agent-output/leads-found.md

# COUNT deployed leads
grep -c '^| [0-9]' /home/successbrian/gotbackup-agent-output/leads-found.md

# INLINE HEADER EDITS
sed -i '3s/old/new/' /home/successbrian/gotbackup-agent-output/leads-found.md

# STRIP OLD FOOTER
head -n -3 /home/successbrian/gotbackup-agent-output/leads-found.md > /tmp/gb-working.md
```

## Multi-line Appends (New Cycle Content)

Use `execute_code` with Python for assembly, then copy:

```python
from hermes_tools import terminal, write_file
import subprocess

# 1. Strip old footer
terminal("head -n -3 leads-found.md > /tmp/gb-working.md")

# 2. Build new content in Python (execute_code has full file I/O)
new_cycle = """[full cycle markdown content]"""

# 3. Concatenate
with open('/tmp/gb-working.md', 'r') as f:
    old = f.readlines()
old[2] = new_header_line1 + '\n'
old[3] = new_header_line2 + '\n'
with open('/tmp/gb-final.md', 'w') as f:
    f.writelines(old)
    f.write(new_cycle)

# 4. Copy to final location
terminal("cp /tmp/gb-final.md /home/successbrian/gotbackup-agent-output/leads-found.md")
```

## CRITICAL: Always Backup First

```bash
cp /home/successbrian/gotbackup-agent-output/leads-found.md \
   /home/successbrian/gotbackup-agent-output/leads-found.md.bak.cycleNNN
```

## Cross-Reference Technique (Batch)

Combine all candidate names into a single for-loop to avoid per-name latency:

```bash
for name in "Name One" "Name Two" "Name Three"; do
  count=$(grep -ci "$name" /home/successbrian/gotbackup-agent-output/leads-found.md 2>/dev/null || echo 0)
  echo "$count | $name"
done
```

**Watch for:** Candidate names with 1 match may be in pipeline notes (not deployed). Always verify by checking the matching line with `grep -n`.

## Verification After Insertion

```bash
# Line count should increase
wc -l /home/successbrian/gotbackup-agent-output/leads-found.md

# Last lead number
grep -oP '^\| \K[0-9]+' /home/successbrian/gotbackup-agent-output/leads-found.md | tail -1

# Check for double separators
grep -c '^---$' /home/successbrian/gotbackup-agent-output/leads-found.md
