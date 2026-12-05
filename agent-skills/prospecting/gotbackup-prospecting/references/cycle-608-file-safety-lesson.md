# File Safety: Leads File Append Patterns

## The Problem
The leads-found.md file at `/home/successbrian/gotbackup-agent-output/leads-found.md` is 4MB+ (24K+ lines) and accumulates over hundreds of cycles. Any operation that reads the full file and writes it back risks data loss if the read is truncated, interrupted, or fails.

## Safe Patterns (Always Use)

### 1. Header updates via patch()
```python
patch(
    path="/home/successbrian/gotbackup-agent-output/leads-found.md",
    old_string="> **Total leads in this list:** 4322 -- CYCLE #607...",
    new_string="> **Total leads in this list:** 4332 -- CYCLE #608..."
)
```

### 2. Appending new cycle via terminal
```bash
cat >> /home/successbrian/gotbackup-agent-output/leads-found.md << 'ENDOFENTRY'
---

## CYCLE #608 DEPLOYMENT...
ENDOFENTRY
```

### 3. Backup before any modification
```bash
cp /home/successbrian/gotbackup-agent-output/leads-found.md \
   /home/successbrian/gotbackup-agent-output/leads-found.md.bak.cycle608
```

## Unsafe Patterns (Never Use)

### Python file I/O — EQUALLY DANGEROUS AS write_file
```python
# NEVER DO THIS - overwrites entire 4MB file
with open('/home/successbrian/gotbackup-agent-output/leads-found.md', 'w') as f:
    f.write(content)  # If content read was truncated, entire file is destroyed
```

### write_file tool
```python
# NEVER DO THIS on leads-found.md
write_file(path="/home/successbrian/gotbackup-agent-output/leads-found.md", content=...)
```

Both patterns load the entire 4MB file into memory, modify it, and write it all back. If any step fails (memory, disk, network), the file is lost.

## Why patch() + cat >> Are Safe
- `patch()` does a targeted find-and-replace on specific sections, never touching the rest of the file
- `cat >>` appends to the end without reading or modifying existing content
- Both operations are atomic and don't require loading the full file into memory