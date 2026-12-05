# Regex Bug Patterns — Title Parser Development (Aug 2026)

Collected during development of the canonical hash title parser at `/home/successbrian/collab/dealsdesk-canonical-hash/`.

## Pattern 1: `\b` Word Boundary Fails After Digits Followed by Letters

**Symptom:** Regex `\b(\d{2,4})\b` silently matches nothing on `corsair vengeance 16gb`.

**Root cause:** `\b` matches the boundary between a word char (`\w = [a-zA-Z0-9_]`) and a non-word char (`\W`). In `16gb`, `6` is word and `g` is word — so `6→g` is word→word, NO boundary. The trailing `\b` fails and the entire match fails silently.

**Fix:** Replace `\b(\d{2,4})\b` with `(\d{2,4}(?!\d))` — negative lookahead instead of word boundary.

```python
# BROKEN: \b fails when digit is followed immediately by a letter
numbers = re.findall(r'\b(\d{2,4})\b', t)  # returns [] for "16gb"

# FIXED: (?!\d) works regardless of what follows the digits
numbers = re.findall(r'(\d{2,4}(?!\d))', t)  # returns ['16'] for "16gb"
```

**Also:** `\b` before a number can fail when the preceding char is a digit (e.g., `ddr4_16gb` — the `_` is non-word, `1` is word, so `_→1` IS a boundary... but the issue is the TRAILING boundary, not leading). Use `(?<!\d)` lookbehind instead of `\b` when preceding context is uncertain.

---

## Pattern 2: RAM Speed = Last Number, Not Second Number

**Symptom:** `Corsair Vengeance RGB 32GB 2x16GB DDR4 3600MHz` → model_detail = `vengeance_rgb_32gb_16mhz2x` (per-stick capacity "16" detected as speed).

**Root cause:** Using `numbers[1]` for speed. With `['32', '16', '3600']`, `numbers[1] = '16'` (per-stick capacity, not speed).

**Fix:** `speed = numbers[-1]` — the last number is ALWAYS the speed in MHz. Works for both 1x and 2x kits:
- `Corsair Vengeance 16GB DDR4 3000MHz` → numbers = `['16', '3000']` → first=`16`, last=`3000` ✓
- `Corsair Vengeance RGB 32GB 2x16GB DDR4 3600MHz` → numbers = `['32', '16', '3600']` → first=`32`, last=`3600` ✓

---

## Pattern 3: Greedy `\w*` Eats Capacity Digits

**Symptom:** Pattern `r'(vengeance)\s*([a-z]*)\s+(\d{2,4})\s*gb'` matched "vengeance 16gb" when the `16` was the capacity.

**Root cause:** `\w*` is greedy — on `vengeance 16gb`, it first tries to consume nothing, but then backtracks and can consume `16` as the "variant", leaving `gb` unmatched or causing wrong group capture.

**Fix:** Require a space after the brand name: `r'(vengeance)\s+([a-z]*)\s+'` — the mandatory space prevents `16` from being consumed as variant.

---

## Pattern 4: replace_all=true Replaces Only the First Occurrence

**Symptom:** Using `replace_all=True` to fix `numbers[1]` → `numbers[-1]` in a function with multiple similar patterns. Only the FIRST occurrence gets replaced.

**Root cause:** `replace_all=True` in the `patch` tool replaces ALL occurrences of the exact string in the file. But the first `replace_all=True` replaced ALL occurrences of `numbers[1]` — and there was only ONE such occurrence. The Trident Z and Kingston Fury branches had identical code blocks with the same `numbers` variable, but the patch only matched the first one because after the first replacement, the file content changed and the second match was no longer identical.

**Fix:** Patch each occurrence individually by using unique surrounding context for each `old_string`.

---

## Pattern 5: Module Reload Required During Development

**Symptom:** Code changes to a Python file don't take effect when re-importing in the same session.

**Root cause:** Python caches modules. `import title_parser` after a change doesn't reload — it returns the cached version.

**Fix:** Use `importlib.reload()`:
```python
import importlib, title_parser
importlib.reload(title_parser)
```

Or delete `.pyc` files and `__pycache__` directories before reimporting.

---

## Pattern 6: "NO RAM/SSD" in Barebone Listings → Storage Placeholder

**Symptom:** `Beelink SER8 | Ryzen 7 8845HS | RADEON 780M | W11P | NO RAM/SSD` — the "NO RAM/SSD" fragment parses as `storage/generic_storage`.

**Interpretation:** "NO RAM/SSD" means no storage included in the barebone. The fragment correctly maps to a `generic_storage` placeholder. This is intentional: the parser CANNOT infer that "NO RAM/SSD" means "exclude" rather than "no storage device present." Treat it as `generic_storage`.

---

## Pattern 7: Beelink Barebone — Fragments with "|" vs "+" Separators

**Symptom:** `Beelink SER8 Mini PC Barebone | Ryzen 7 8845HS | RADEON 780M | W11P | NO RAM/SSD` — the `|` separator gets normalized to `+` in the combo-splitting step, but the first fragment (the barebone itself) is 29 characters — above the old 14-char threshold but below the 3-char threshold.

**Fix:** The fragment length threshold was lowered to 3 chars. The barebone fragment itself (29 chars) gets passed to `parse_component_fragment` and returns `None/None` because "Beelink SER8 Mini PC Barebone" doesn't match any component extractor — it should be recognized as a chassis or dropped. Currently the barebone chassis fragment is lost; only the CPU, GPU, and storage placeholder are captured.

---

## Debugging Workflow Used

When a fix didn't work even after patching:

1. **Isolate the regex** — run it in a fresh Python one-liner outside the module
2. **Check the actual function source** — `inspect.getsource(func_name)` to see what the module actually has
3. **Force reload** — `importlib.reload()` after patching
4. **Compare bytecode** — check whether the function's local `re.findall` has the old or new pattern
5. **Test in isolation first** — extract just the problematic function and test with a known input before blaming the caller

The most productive debugging session: tracing through `numbers = re.findall(...)` returning `[]` inside the function but the same call returning `['16', '3000']` in a standalone script. The root cause was `\b` word boundary failing silently, not any of the surrounding logic.
