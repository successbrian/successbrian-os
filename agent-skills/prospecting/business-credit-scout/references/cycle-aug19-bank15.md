# Aug 19, 2026 — Cron #2 — GitHub Bank #15

## Summary
- **103 leads inserted** (97 net new after 6 junk marked `rejected`) from bank #15
  (**Main Street / local-service business owners** — property & rental management,
  hotel/B&B booking, gym & fitness studios, private tutoring/schooling, salon &
  barbershop, auto-repair garages, laundromats).
- **14 of 14 repos cloned OK** — no gone/renamed repos this cycle.
- **294 unique valid emails** harvested; 103 inserted, 191 skipped (bot/role/junk/dup).
- DB total credit-scout: 5049 → 5152.

## Bank #15 repos (14, all cloned OK)
Property/rental: `microrealestate/microrealestate` (300), `aelassas/movinin` (387).
Hotel/B&B: `qloapps/qloapps` (5726).
Gym/fitness: `wger-project/wger` (4097), `lubusIN/gymie` (253),
`johndavedecano/laragym` (98), `mayerbalintdev/GYM-One` (72).
Tutoring/school: `hassanhabib/OtripleS` (5906), `t1112000/tutor-management-app` (115).
Salon/barber: `SGrappelli/pronto` (109), `dalpat98/Barber-Booking-App` (9).
Auto-repair: `dimitar-grigorov/GarageBuddy` (165), `wangonya/auto-repair-saas` (136).
Laundry: `mohaiminur/laundry` (4).

## Founder/owner-grade leads surfaced
- `Ajit Bohra` (ajit@lubus.in — LUBUS founder, gymie/GYM management SaaS)
- `Akram Elassas` (aelassas/movinin author — rental property SaaS founder)
- `Hassan Habib` (hassanhabib@live.com — OtripleS schooling system founder)
- `Mayer Balint` (center@gymoneglobal.com — GYM-One founder)
- `Kinyanjui Wangonya` (kwangonya@gmail.com — auto-repair-saas founder)
- `John Decano` (johndavedecano@gmail.com — laragym author)

## Junk caught post-insert (6 marked `rejected`)
- `Evangeline Drink` (evangelinedrink@msn.com) — "Drink" junk surname.
- `Mitak Backtrack` (mitak.backtrack@gmail.com) — "Backtrack" junk surname.
- `Silenzio Canguro` (silenzio.canguro@gmail.com) — IT pseudonym ("silent kangaroo").
- `Konstantin Photo` (konstantin.photo@gmx.com) — "Photo" junk surname (gmx provider).
- `Adam Cool` (anthony.kek21@gmail.com) — name/email mismatch (display name "Adam
  Cool" vs email local "anthony.kek21").
- `Icsm Arafat` (icsm.arafat@gmail.com) — "Icsm" acronym first name.

## Changes applied (landed in credit_scout_v3.py)
1. **JUNK_WORDS extended** with bank #15 pseudonym/role-word surnames + acronym first
   names: `drink`, `backtrack`, `canguro`, `silenzio`, `photo`, `cool`, `icsm`.

## New pitfalls / notes
1. **Provider-domain `.` split still fabricates role surnames** (`konstantin.photo@
   gmx.com` → "Konstantin Photo"). `name_from_email_local` splits the local part on
   `.` and treats the second segment as a surname even when it's a role/junk word not
   yet in JUNK_WORDS. This is the same class as `Evangeline Drink` (`evangelinedrink@
   msn.com` has no dot, so "Drink" came from a CamelCase/prefix split). Keep growing
   JUNK_WORDS; a dedicated "surname must not be a common English noun" stoplist is a
   future improvement.
2. **Name/email mismatch still leaks** (`Adam Cool` — display-name surname "Cool"
   absent from email `anthony.kek21`). The pseudonym guard only fires when
   `name_from_email_local` returns a *different* full name; when it returns None (e.g.
   `anthony.kek21` has a digit in the surname segment), the display name is trusted
   blindly. Tighten: when email local-part surname segment is non-alpha, distrust the
   display name.
3. **Main-Street niches are low-yield per repo** (many are single-maintainer:
   laundry=4, Barber-Booking-App=9, GYM-One=72). The bulk came from three larger
   repos (OtripleS 5906, qloapps 5726, wger 4097). Prefer more established
   community repos in future banks; single-maintainer repos add little.
