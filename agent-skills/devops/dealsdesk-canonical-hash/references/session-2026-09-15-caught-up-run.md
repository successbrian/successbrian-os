# Sep 15, 2026 — Caught-up run (0 listings processed)

**Run type:** Explicit zero-work run (user-requested)
**Preflight:** 0 unindexed of 40,507 total (including NULL-title filter)
**Script stdout:** `No more rows. Done. Total: 0` / `Backfill complete. 0 listings processed.`
**Exit code:** 0
**ERROR batch lines:** none
**DB ground truth:** 0 unindexed (all-listing coverage), parsed_at 0|NULL (5-min window)
**Summary log:** Appended via leading-newline printf convention; trailing byte `0a` verified

## Key learning: Regex validation fragility

The full-regex validation pattern documented in "Append-entry validation" (containing em dash `—` and pipe `|`) **can fail in bash `[[ =~ ]]` inside double-quoted contexts** even when the entry is syntactically correct. Symptoms:
- Pattern rejects valid entries
- Error message shows entry with backslash-escaped spaces

**Workaround:** Simpler multi-condition check:
```bash
if [[ ! "$entry" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2} ]] || [[ ! "$entry" =~ Backfill\ complete\. ]] || [[ ! "$entry" =~ parsed_at\ 0\|NULL ]]; then
  printf 'Refusing: entry validation failed\n' >&2; exit 1
fi
```