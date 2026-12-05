# Cycle #52 Insertion Pattern — Working Example

## Context

Cycle #52 deployed 15 leads across 3 pipelines: 5 Social Workers, 5 Community Health Workers (FINAL), 5 Speech-Language Pathologists (OPENING). Two different insertion techniques were required.

## Technique 1: `re.sub()` for section-boundary insertions (SW + SLP)

Works when inserting between two known section headers with variable blank lines between them.

```python
import re
content = open(FILE).read()

# Insert between last SW entry and ## EDUCATORS
sw_pattern = r"(\| 541 \|.*npi_chicago_micro / oliabo_leads \|\n)(\n*)(## EDUCATORS)"
content = re.sub(sw_pattern, r'\1' + sw_leads + r'\3', content)

# Insert new SLP section between last HE entry and ## DENTISTS  
slp_pattern = r"(\| 486 \|.*npi_chicago_micro / oliabo_leads \|\n)(\n*)(## DENTISTS)"
content = re.sub(slp_pattern, r'\1' + slp_section + r'\n\3', content)
```

The `\n*` wildcard handles variable whitespace between sections — confirmed reliable across Cycles #28, #35, #52.

## Technique 2: `str.replace()` for unique-anchor insertions (CHW)

When inserting after a specific numbered entry (e.g., #546 Emma Matias) before a specific next entry (e.g., #395 Marla Cohn Solomon), `str.replace()` with exact match on a unique multi-line string works. BUT ONLY after verifying pipe format with `cat -A`.

### Step 1: Verify pipe format (CRITICAL)
```bash
sed -n '238,240p' leads-found.md | cat -A
```
The output showed `||| 395 |` (THREE pipes), NOT `|||| 395 |` (four pipes) as the visual file viewer suggested. UTF-8 em dashes near the pipes caused the viewer to misrepresent the count.

### Step 2: Build exact anchor with verified pipe count
```python
old = """npi_chicago_micro / oliabo_leads |

||| 395 | **Marla Cohn Solomon**"""  # THREE pipes, not four

new = """npi_chicago_micro / oliabo_leads |

||| 552 | **Marketta Mccollough** | ...
...
||| 556 | **Bernadette Montez** | ...

||| 395 | **Marla Cohn Solomon**"""

content = content.replace(old, new)
```

### Why this failed twice before succeeding
1. First attempt: used `re.sub()` with regex pattern — failed because `.*` in `\| 546 \|.*...` was greedy across two #546 instances
2. Second attempt: used `str.replace()` with `|||| 395` (four pipes) — failed because actual content had `||| 395` (three pipes)
3. Third attempt: verified pipe count with `cat -A`, used correct `||| 395` — SUCCEEDED

## Header update

Header updates MUST use `patch` with exact `old_string`/`new_string`, never regex:
```python
# CORRECT:
patch(old_string="> **Last updated:** 2026-08-06 07:48 UTC — Altair Heartbeat Cycle #51\n> **Total leads in this list:** 546",
      new_string="> **Last updated:** 2026-08-06 08:15 UTC — Altair Heartbeat Cycle #52\n> **Total leads in this list:** 561")

# WRONG (cycles #27, #47 both produced concatenated headers):
re.sub(r"> \*\*Last updated:.*\*\*", new_header, content)  # greedy .* overshoots
```

## Key lesson

When `str.replace()` or `re.sub()` fails silently on a multi-line anchor, use `sed -n 'N,Mp' file | cat -A` to inspect raw bytes. Pipe characters near UTF-8 multi-byte characters (em dashes, curly quotes) are frequently miscounted by visual inspection.
