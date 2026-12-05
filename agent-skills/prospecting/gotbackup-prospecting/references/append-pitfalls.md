# Append Pitfalls — leads-found.md (UPDATED Cycle #338)

## CRITICAL: Complete rewrite after Cycle #338 file corruption

The leads file is ~1.5MB and represents irrecoverable accumulated work. The following methods have been tested to destruction. **Only binary append survives.**

## DEPRECATED: Heredoc append (breaks on `&`)
```bash
cat >> file << 'EOF' ... EOF
```
Fails when content contains `&` — shell interprets as background operator even inside quoted heredoc.

## DEPRECATED: Temp file then cat (breaks on newline collapse)
```python
write_file(path="/tmp/gb-cycleXXX.md", content="...")
terminal(command="cat /tmp/gb-cycleXXX.md >> leads-found.md")
```
The `write_file` + `cat` pipeline works for special characters but the Python string handling between reads and writes can silently collapse newlines when the content is large and reconstructed from list manipulation.

## DEPRECATED: Python text-mode `write()` or `writelines()` (CATASTROPHIC)
```python
with open(file, 'w') as f:
    f.writelines(lines)  # 8,393 lines → 1 line
```
**DO NOT USE.** This destroyed the entire file in Cycle #338. Text-mode writes on reconstructed line lists collapse all newlines.

## CURRENT: Binary append (PROVEN SAFE — Cycle #338 recovery)

**Template:** `references/safe-append-pattern.py`

```python
with open(LEADS_FILE, 'rb') as f:
    raw = f.read()
raw = raw.rstrip(b'\n') + b'\n'

new_block = b"""
...content as raw bytes...
"""

with open(LEADS_FILE, 'ab') as f:
    f.write(new_block)
```

**Why it works:** Binary mode (`'ab'`) preserves every byte exactly. No text-mode newline translation. No shell metacharacter interpretation. Write script to `/tmp/`, execute, verify with `wc -l`.

## Recovery when things go wrong

1. Restore from most recent `.bak.cycle*` backup: `cp leads-found.md.bak.cycle335 leads-found.md`
2. Re-apply lost cycles from session history or DB re-query
3. Full post-mortem: `references/file-safety-lessons-cycle338.md`
