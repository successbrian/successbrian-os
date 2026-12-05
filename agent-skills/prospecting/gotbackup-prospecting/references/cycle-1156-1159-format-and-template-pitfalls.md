# Cycle 1156–1159: Format Updates & Template Propagation Pitfalls

## 9-Pipe Prefix (not 8 — corrected in Cycle #1156)

The `build_lead_row()` function in production cycle scripts (cycle1156+) emits **9 leading pipes**:

```python
return f"||||||||| {pid} | **{name}** | {prof} | {location} | {blurb} | {source_tag} | {email} ||"
```

The header uses **13 pipes** (`|||||||||||||`), and the footer uses a single leading/trailing pipe.

**Gotcha:** The `ID_RE` regex (`\|+\s*(\d{6,})\s*\|`) matches any 2+ leading pipes, so all historical formats still parse. But new entries must use 9 pipes to match `build_lead_row()` output.

## Docstring Template Propagation Bug

When creating a new cycle script from the previous one via `cp` + `sed`, the global substitution `sed 's/Cycle 1158/Cycle 1159/g'` corrupts the **docstring's own "Improvements over Cycle N" header line**, producing self-referential text:

```
Improvements over Cycle 1159:  ← WRONG — should say "Cycle 1158"
```

### Correct workflow for cloning a cycle script

1. Copy the previous cycle script:
   ```bash
   cp cycleN_find_apply.py cycleN+1_find_apply.py
   ```

2. Use **targeted, line-specific** sed replacements, NOT global:
   ```bash
   # Only update the header comment, cycle number, and file paths
   sed -i \
     -e '3s/Cycle N/Cycle N+1/' \
     -e "s/RUN_LOG    = '.*cycleN_run.log'/RUN_LOG    = '...cycleN+1_run.log'/" \
     -e "s/STDOUT_JSON = '.*cycleN_stdout.json'/STDOUT_JSON = '...cycleN+1_stdout.json'/" \
     -e "s/LOCKFILE   = '.*cycleN.lock'/LOCKFILE   = '...cycleN+1.lock'/" \
     -e 's/CYCLE_NUM  = N/CYCLE_NUM  = N+1/' \
     cycleN+1_find_apply.py
   ```

3. **Manually fix** the docstring "Improvements over Cycle" line:
   ```python
   # In cycleN+1, this should read:
   """Improvements over Cycle N:  ← NOT "N+1"
   ```

### Why this matters

The docstring describes what changed in THIS cycle relative to the PREVIOUS one. If sed blindly bumps the number, it reads "Improvements over Cycle 1159" inside cycle 1159's own file — nonsensical and confusing for future debugging.

## npi_atlanta State Fallback (console vs file)

When querying `npi_atlanta`, the `state` column is often empty in the raw DB rows. The `build_lead_row()` function applies a source-derived fallback:

```python
if not state and 'npi_atlanta' in source_lc:
    state = 'GA'
```

**Console output** during the query loop shows the raw parsed state (blank), e.g.:
```
✓ 240469209 | Camille Brown | Nurse | Cartersville,  | camilla.brown@ndbt.com
```

**File output** shows the corrected state:
```
||||||||||| 240469209 | **CAMILLE BROWN** | Nurse | Cartersville, GA | ...
```

This is **not a bug** — the console prints the pre-`build_lead_row` state, and the function correctly applies the GA fallback. Do not panic when the console shows a blank state for npi_atlanta nurses; verify the file entry instead.
