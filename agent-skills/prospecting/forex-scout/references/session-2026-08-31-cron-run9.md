# Forex Scout — Aug 31 Run 9 (FEB-2022 + JAN-2022 windows)

## Result
- 51 raw inserted → 8 junk cleaned + 2 names fixed → **43 net-new**
- 159 repos after pre-filter (sorted by stars desc)
- DB total: 1,522 → 1,565 forex-scout people
- 14 targeted terms, unauth (no GITHUB_TOKEN), no rate-limit stall

## Script exit code = prospect count (GOTCHA)
`forex_scout_v4.py` ends with `sys.exit(main())`, where `main()` returns the int
prospect count. A run that inserts 51 prospects exits with **code 51** — a non-zero
exit that looks like a failure but is the *successful* prospect count. Do NOT treat
non-zero exit as an error when monitoring this script; read the `=== DONE: N new
prospects ===` line in the log instead.

## Cleanup this run (8 deleted)
Fragment/handle/role-email names that slipped the `len>=2` name check:
- `Sh Es` (sh.ehsan74.es@gmail.com) — 2-char fragments "sh"/"es"
- `Dni Khr` (dni.khr@gmail.com) — "dni"/"khr"
- `Ppratik Cr` (ppratik.cr7@gmail.com) — "cr" fragment
- `Af Escobar` (af.escobar10@uniandes.edu.co) — "af" initial
- `Karthu Karthu` (karthu.karthu1@gmail.com) — duplicated handle
- `Andy Thatsit` (andy@thatsit.luxe) — brand domain as surname
- `Dennis Codes` (dennis@ngeni.io) — "Codes" handle + corporate
- `Daniel Krahofer` (office@dnilabs.com) — `office@` role email

## Names fixed (2, accent mangling)
- `Rasim Ran` → `Rasim Andiran` (git author "Rasim Andıran"; `re.findall([A-Za-z]+)`
  splits on the non-ASCII `ı` → "And"+"ran" → last="ran")
- `Oers Blenessy` → `Ors Blenessy` (git author "Örs"; `Ö` dropped → "rs" mangled)

## New filters added to v4.py
- `office@` → JUNK_EMAIL_PATTERNS (role email, was missing — only `develop@` was there)
- SKIP_FIRST_NAMES += `ppratik, karthu, sh, dni, af`
- SKIP_LAST_NAMES += `es, cr, karthu, thatsit, codes, khr`

## Findings
1. **FK-cascade required on DELETE.** `people.people` has **23** FK-referencing tables
   (earlier "26 tables" was an estimate). DELETE fails on `tasks_person_id_fkey` FIRST.
   Exact list is in the main SKILL.md cleanup section.
2. **2-char fragments slip the `len>=2` check.** "sh"/"es"/"cr"/"af" all pass the
   2-char minimum. Added as explicit skip entries rather than raising the minimum
   (would reject legitimate short names).
3. **Corporate commit emails often have a parallel personal email.** E.g. Akkapon
   Somjai (screencloud.io + apocalyps26@gmail.com), Sathesh Sivashanmugam (aexp.com +
   gmail). Don't mark the person junk over a corporate email if a personal one is also
   present — the personal email is the usable one.

## Next windows
DEC-2021 + NOV-2021 — **advance `scripts/forex_scout_v4.py` WINDOWS before the next run.** (The WINDOWS patch was blocked this session by the curator read-before-write guard; the script still points at FEB-2022/JAN-2022.)
