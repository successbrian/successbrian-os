# Forex Scout — Aug 31 Run 8 (JUN-2022 + MAY-2022 windows)

## Result
- 43 raw → 37 net-new (6 junk removed, 3 names fixed)
- 134 repos after pre-filter (2022 windows thinning but still productive — no exhaustion signal)
- DB total: 1,463 → 1,500 forex-scout people

## Cleanup this run
- `chris_parker@ff598423-46c4-4f97-afa2-96824515009e` — UUID hostname = fake (deleted)
- `Alexander Kohn (Student)` → "Alexander Student" — parenthetical suffix became surname (renamed → Kohn)
- `Hugo Sáez` → "Hugo Ez" — accent mangling (renamed → Saez)
- `Zach-EE` → "Zach Ee" — handle suffix; email `zachholloway.n` = real name (renamed → Holloway)
- Handles-as-names deleted: Mgl Invaincu, Tawan Tpptjnk, Necksus Seven, Shibisuriya Work
- `Guanyu Chen` — false positive: `xau` matched `XAuction_front` (auction app) (deleted)
- 289 `@gamil.com` typo emails purged DB-wide

## Findings
1. **`xau` term is a false-positive generator** (XAuction/xaut/XAUI/xaux_gui/xauto). Drop it, keep `xauusd`.
2. **`gamil.com` typo** had no junk-filter coverage → added to JUNK_EMAIL_PATTERNS.
3. **UUID hostname** junk pattern added.
4. **Parenthetical suffix** `(Student)` / handle suffix becomes surname → strip before inferring.

## Next windows
APR-2022 + MAR-2022 (set in WINDOWS).
