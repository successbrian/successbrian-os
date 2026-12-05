# Cycle #54: `str.find()` Section-Header Anchor Insertion Pattern

**Date:** 2026-08-06, Cycle #54  
**Problem:** `re.sub()` with a lead-number anchor (`|||| 576 | **Dena Bermann**`) failed because the pipe count in the regex (`||||`) didn't match the actual bytes (`|||`).  
**Solution:** Use `str.find()` with a STABLE section header as the anchor instead of trying to match a specific lead row.

## The Pattern

```python
filepath = "/home/successbrian/gotbackup-agent-output/leads-found.md"

with open(filepath, 'r') as f:
    content = f.read()

# Build new_leads string with all 15 new entries...

# Find the section header — a stable, unchanging anchor
anchor = "## DENTISTS & DENTAL PROFESSIONALS\n"
idx = content.find(anchor)
if idx == -1:
    print("ERROR: section not found!")
    exit(1)

# Insert new leads BEFORE the section header
new_content = content[:idx] + new_leads + "\n" + content[idx:]

with open(filepath, 'w') as f:
    f.write(new_content)
```

## Why This Beats `re.sub()` Every Time

| Issue | `re.sub()` with lead pattern | `str.find()` with section header |
|-------|------------------------------|----------------------------------|
| Pipe format | Must match exact pipe count (`\|\|\|\|` vs `\|\|\|`) | No pipes involved |
| Regex escaping | Must escape `\|`, `\*`, `\n` | No regex needed |
| Newline count | Must match exact `\n\n\n` count | Inserts before anchor, newlines don't matter |
| UTF-8 chars | Emoji/dashes break visual matching | Section headers are plain ASCII |
| Anchor stability | Lead text changes every cycle | Section headers NEVER change |

## Verification

After insertion, always verify:
```bash
grep -c "CYCLE <N>" leads-found.md      # Should equal lead count (e.g., 15)
grep "<specific name>" leads-found.md    # Spot-check a few entries
```

## Section Headers as Anchors — The Full Map

These section headers in `leads-found.md` are stable anchors suitable for `str.find()`:

```
## DENTISTS & DENTAL PROFESSIONALS
## ATTORNEYS & LEGAL PROFESSIONALS
## EDUCATORS (Teachers, Superintendents, Coaches)
## SMALL BUSINESS OWNERS & ENTREPRENEURS
## PASTORS & CHURCH LEADERS
```

For NPI Chicago pipeline insertions, `## DENTISTS & DENTAL PROFESSIONALS` is the most common insertion point — all NPI Chicago leads (SW, SLP, MFT, CHW) are inserted just before this header.
