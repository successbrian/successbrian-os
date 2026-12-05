# Crypto Scout Mid-size Hardening

Use this reference when maintaining `crypto_scout_midsize.py` or `crypto_scout_midsize_v2.py`, especially after parser, email, or database changes.

## Durable fixes

1. **Parse parenthetical author names before strict guards.** Convert `handle (First Last)` to `First Last` before checking capitalization, digits, and bot tokens. Otherwise a valid real name is rejected because the handle or punctuation fails the guard.
2. **Use real line boundaries.** Parse subprocess output with `stdout.splitlines()`. Do not use `stdout.split('\\n')`, which splits on the two-character backslash-n sequence instead of newlines.
3. **Keep strict regexes literal and simple.** Use raw strings such as `r'^[\\d.]+$'`, `r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$'`, `r'\\d'`, and `r'^(\\S+)\\s+\\((.+)\\)\\s*$'`.
4. **Pass SQL as an argv element.** Run psql with `subprocess.run(["psql", "-h", ..., "-c", sql])`; do not build a shell command containing names, emails, or SQL punctuation. Escape single quotes in interpolated SQL values, or use a parameterized database client when available.
5. **Verify insertion narrowly.** Treat success as `returncode == 0` plus the expected `INSERT 0 1` output, then run a JOIN verification for the person/email pair.

## Focused verification recipe

Use an OS-safe temporary script under `/tmp` with a `hermes-verify-` prefix. Keep it ad hoc and delete it after the run.

Check all changed modules with:

```bash
python3 -m py_compile scripts/crypto_scout_midsize.py scripts/crypto_scout_midsize_v2.py
```

Then exercise the behavior directly:

- valid and invalid personal emails;
- normal and parenthetical author names;
- a patch response containing CRLF line endings;
- `insert_lead()` with a name containing an apostrophe;
- mocked `subprocess.run` to assert psql receives an argv list, SQL is the final `-c` argument, and no `shell=True` option is present;
- source assertions that `stdout.splitlines()` is present and the literal `split('\\n')` bug is absent.

Report this as **ad-hoc verification passed**, not as full-suite green, unless the repository's canonical test suite was also run.

## Safety notes

- Do not insert a candidate until email validation, name parsing, cross-source email deduplication, and name-collision checks have all passed.
- Preserve the atomic CTE pattern so a new person and email are created together.
- Keep the verification script temporary; do not commit session-specific fixtures unless they become reusable regression tests.
