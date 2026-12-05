# File Safety Lessons — Cycle #338 Recovery (2026-08-11)

## Critical Failures Discovered

### 1. Python `writelines()` COLLAPSES newlines (CATASTROPHIC)
**What happened:** Used `lines = f.readlines()` then `f.writelines(lines)` after list manipulation. File went from 8,393 lines to 1 line — all newlines collapsed.

**Root cause:** When manipulating lines from `readlines()` and reconstructing via list concatenation (`original_before + original_after + ['\n'] + my_content`), the newline preservation is fragile. Text-mode writes can silently mangle.

**PROVEN FIX:** Binary-mode append. Write a Python script to `/tmp/`, open in `'ab'` mode, write raw `b'...'` bytes. See `references/safe-append-pattern.py` for the template.

### 2. 6-pipe vs 7-pipe format mismatch (WRONG INSERTION POINT)
**What happened:** Script searched for `lines[i].strip().startswith('|||||| ')` (6 pipes + space) but the actual entries use `|||||||` (7 pipes). The scan found a match at an old entry mid-file instead of the true last entry, causing insertion at line 2,896 instead of line 8,390.

**Fix:** Always verify the actual format used before writing detection logic. Check the last few entries with `tail -20`.

### 3. `write_file()` from Python is just as dangerous as the `write_file` Hermes tool
**What happened:** Using `with open(file, 'w') as f: f.write(content)` in a Python script collapsed the file to 1 line when the content string had newline issues.

**Rule:** NEVER use text-mode `'w'` for any operation on `leads-found.md`. Only `'ab'` (binary append) or `patch()`.

## Proven Safe Workflow (tested in Cycle #338 recovery)

1. **Always create .bak first:** `cp leads-found.md leads-found.md.bak.before_cycleNNN`
2. **Write append script to /tmp:** `write_file("/tmp/gb_append_cycleNNN.py", ...)`
3. **Use binary mode:** `with open(file, 'ab') as f: f.write(b"...")` 
4. **Verify with `wc -l`:** Always check line count after modification
5. **Update headers with `patch()`:** Never re-write the whole file for header changes

## Recovery Resources

- **Cycle backups:** `/home/successbrian/gotbackup-agent-output/leads-found.md.bak.cycle*`
- **Most recent:** `leads-found.md.bak.cycle335` (8,160 lines, end of Cycle #334)
- **Session history:** `~/.hermes/sessions/` for raw transcripts of lost cycles
