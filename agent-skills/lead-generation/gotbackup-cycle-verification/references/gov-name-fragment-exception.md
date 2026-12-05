# .gov Name-Fragment Exception Pattern (Cycle #1177 Fix)

## Problem
`is_bad_email()` used a blanket `.gov` rejection (`if re.search(r'@.*\.gov$', email, re.I): return True`) that blocked ALL government emails, including legitimate professionals (Texas nurses with .gov work emails, county employees, city inspectors). This caused 0/522 verified leads on Cycle #1177 Sep 19.

## Fix Pattern
Replace the blanket `.gov` rejection with a name-fragment exception:

```python
def is_bad_email(email, first="", last=""):
    ...
    if re.search(r'@.*\.gov$', email, re.I):
        if first and has_name_fragment(first, local):
            return False
        if last and has_name_fragment(last, local):
            return False
        return True
```

## Prerequisites
- `has_name_fragment(name, text)` function must exist (3+ char fragment matching, case-insensitive)
- `NICKNAMES` dict must exist (jackie→jacqueline, dave→david, etc.)
- Call sites must pass `first` and `last`: `is_bad_email(email, first, last)`

## Multi-File Patching Checklist
When patching across multiple script locations, verify ALL copies compile with `ast.parse()`. Check:
1. All copies compile — variant files may have pre-existing structural issues (indentation errors in try/finally blocks)
2. `is_bad_email(email)` calls updated to `is_bad_email(email, first, last)` at ALL call sites
3. `NICKNAMES` and `has_name_fragment()` present in ALL files (may need adding to variant copies)
4. `SQL_FREE_EMAIL_FILTER` and `JUNK_DOMAINS` reviewed for consistency
5. `theupsstore.com` added to JUNK_DOMAINS (franchise/PO Box pattern)
6. `.comm` TLD typo check added (`domain.endswith('.comm')`)

## GotBackup-Agent-Output Variant Warning
Files in `/home/successbrian/gotbackup-agent-output/` may have structural issues (indentation errors, missing functions) not present in workspace copies. Always verify compilation before and after patching.
