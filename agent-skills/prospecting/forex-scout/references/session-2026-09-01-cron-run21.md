# Sep 1 Run 21 — SEP/AUG-2019 window (Tier 110)

**Result: 18 raw → 16 net-new clean (2 removed post-insert, IDs 285579090–285579111).**

SEP-2019 + AUG-2019 windows mined via 13 terms → 47 repos processed (sorted by stars desc).
**0 RATE LIMITED** (clean full pass — no re-run needed).

## 2 junk removed (post-insert)

1. **"Lunar Assets"** (ID 285579091) — author name was "Lunar Digital Assets" (a *company*),
   email `yoonhs@uci.edu`. Company-name-as-person false positive.
2. **"Rafael Far"** (ID 285579094) — duplicate fragment of "Rafael Faria"
   (`rafaelr.faria@yahoo.com.br` vs `rfaaelr.faria@yahoo.com.br` — same person, typo'd
   local-part produced a truncated surname).

## Script hardened

- `JUNK_EMAIL_PATTERNS += @lunardigitalassets.com / @uci.edu` (company + institutional email).
- `SKIP_FIRST_NAMES += lunar / fer` ("Lunar Digital Assets" company, "Fer Maiajr" from
  `fer.maiajr@gmail.com` = Fernando Maia Junior mangled).
- `SKIP_LAST_NAMES += assets / maiajr`.

## ⚠️ Patch-tool double-backslash AGAIN (repeat pitfall)

Adding the two `JUNK_EMAIL_PATTERNS` entries via the Hermes `patch` tool re-introduced the
**double-backslash bug** (`\\\\` → `\\` literal in the raw string, so the dot was never escaped
and `is_junk_email` returned False for the new domains). This is the SAME bug documented in
`session-2026-08-30-aug30-run2-rejected.md`. **Fix = byte surgery, not re-patch:** read bytes,
replace the 2-backslash+dot sequence with 1-backslash+dot, write back. Verified via
`py_compile` + `is_junk_email` asserts (all 6 pass) + `re.compile`.

**The lesson that keeps repeating: NEVER add a `JUNK_EMAIL_PATTERNS` entry containing a dot
via the `patch`/`skill_manage(patch)` tool.** Use `write_file` on the whole list or Python
byte surgery. After any edit, ALWAYS run the `is_junk_email` assert block — the module imports
fine and `py_compile` passes even with the broken pattern (it's syntactically valid regex, just
matches the wrong thing), so only the runtime assert catches it.

## 2019 supply status

45 repos (Run 20) → 47 repos (Run 21). Yield still holds (16 net-new, above ~10 exhaustion
floor) but the window pool is shrinking. **Next windows: JUL-2019 + JUN-2019** (already set in
`forex_scout_v4.py`). If a 2019 window drops below ~10 net-new, the GitHub monthly-window source
is at genuine exhaustion — escalate to new sources (MQL5.com developer profiles, Mastodon
fediverse, HN Show HN via GitHub commits).
