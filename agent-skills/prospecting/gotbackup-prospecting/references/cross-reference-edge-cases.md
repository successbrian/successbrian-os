# Cross-Reference Edge Cases

Discovered across Cycles #181, #193, and #197. These are name-format patterns that defeat standard grep-based cross-reference checks.

## 1. Periods in Credential Suffixes (Cycle #197)

**Symptom:** `grep -ci "Laraine Kurisko"` returns 0 but the lead is deployed.

**Cause:** The deployed entry is `Laraine P Kurisko, PhD., LP.` — the period after "PhD." breaks the space-separated word match. grep treats "PhD." as a separate token from the name.

**Additional cases from #197:** "Lyndsey Rikard" returns 0 against "Lyndsey Rikard Osler" (compound last name). "Mark C Goetz" may fail due to middle initial splitting.

**Fix:** Always use `grep -ci "First.*Last"` (dot-star pattern) for EVERY candidate: `grep -ci "Laraine.*Kurisko"`. For compound last names, also try the second component: `grep -ci ".*Osler"`.

## 2. Middle Names and Middle Initials (Cycles #178, #193)

**Symptom:** `grep -ci "Jeff Rocker"` returns 0, but `grep -ci "Jeff.*Rocker"` returns 1.

**Cause:** Deployed as "Dr. Jeff J. Rocker" — the middle initial "J." sits between first and last name.

**Fix:** Dot-star pattern catches both middle-name AND middle-initial variants.

## 3. Legacy Format Entries (Cycle #197)

**Symptom:** `grep -c "||||||.*Max Utterberg"` returns 0, but broader grep finds the entry.

**Cause:** Some pre-#182 entries used `|` prefix instead of `||||||` — a legacy format from cycles 140-155: `| 1544 | **Max Utterberg** | ...`. The 6-pipe grep misses these.

**Entries confirmed in legacy format:** Max Utterberg (#1544), Lyndsey Rikard Osler (#1543). Others may exist.

**Fix:** After `||||||.*` grep, also run a fallback: `grep -ci "Name"` without the pipe prefix. If broader grep returns counts but pipe grep returns 0, the entry exists in legacy format.

## 4. Title Prefixes (Cycle #181)

**Symptom:** `grep -ci "Holly Bailey"` returns 0 against "Dr. Holly A. Bailey".

**Fix:** Use last-name-only fallback: `grep -ci "Bailey"` — then manually verify context for count>0 matches.

## Recommended Cross-Reference Protocol

For each candidate name:
1. `grep -ci "First.*Last"` — dot-star catches middle names/initials
2. If count=0, fall back to `grep -ci "Last"` — catches title prefixes
3. If count=0 but deployment expected (common names), try `grep -ci "||||||.*Last"` — 6-pipe check
4. If still count=0 but suspicion remains, try broader grep without pipes — may be legacy format
5. After deployment, verify with `grep -c "||||||.*Last"` — count should be exactly 1

This is not as clean as a single-pass check but prevents the false negatives that lead to duplicate deployments.
