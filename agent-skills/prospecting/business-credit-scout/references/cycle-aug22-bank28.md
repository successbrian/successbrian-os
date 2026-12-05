# Cycle — Aug 22, 2026 — Bank #28

**Method:** GitHub repo mining, fresh bank #28 (under-mined SMB-operator verticals).
Repos surfaced via GitHub `search/repositories` across car rental, veterinary/pet
care, salon/beauty booking, car wash, insurance, auto repair, childcare, vacation
rental, catering, HR/ATS — then deduped against the mined set via
`list_mined_repos.py` (all 22 verified NEW before cloning; 0 CLONE_FAIL).

**Bank:** `credit_scout_github_bank28.py` — 22 repos.

**Yield:** 169 unique valid emails → 21 founder-grade (grade≥2) → **12 inserted**
(all grade-2 first.last free-mail), 0 skipped. Post-insert cleanup: 1 rejected + 4
name corrections (net 11 clean leads).

**Final clean leads (ids 250994646–250994709):**
- Ajay Khandla — ajay.khandla97@gmail.com (2)
- Aleksandar Tasev — al.taseff@gmail.com (2) [corrected from "Al Taseff"]
- Badal Khatri — badal.khatri0924@gmail.com (2)
- Boyan Stanchev — boyan_stan4ev@hotmail.com (2)
- Shaina Gera — gera.shaina@gmail.com (2) [corrected from "Gera Shaina"]
- Patrik Hajdú — hajdu.patrik1023@gmail.com (2) [corrected from "Hajdú Patrik"]
- Martin Asenov — m.asenov5752@gmail.com (2)
- Igor Minailov — minailov.work@gmail.com (2)
- Muiz Nadeem — muiz.nadeem@gmail.com (2)
- Olha Prysiazhna — olha.prysiazhna@gmail.com (2)
- Pavel Denchev — pav.denchev@gmail.com (2) [corrected from "Pav Denchev"]

**Rejected:** Coder Nadir (coder.nadir@gmail.com, id=250994673) — git author was
the handle "CoderNadir"; `name_from_email_local` split "coder.nadir" into
"Coder"+"Nadir" with "Coder" (role word) as first name.

**Pitfalls discovered / fixes landed:**

**Post-insert verification — mandatory every bank run** (reconfirmed). Four
corrections + one reject surfaced only by grepping the cloned repos for the raw
author lines:

1. **Role-word first name from email local** — `coder.nadir@gmail.com` → "Coder
   Nadir" where "Coder" is a handle/role word. Added `coder` + `programmer` to
   JUNK_WORDS in `credit_scout_v3.py`.
2. **Hungarian name order (family-first)** — `Hajdú Patrik <hajdu.patrik1023@
   gmail.com>`: git display name is family-name-first ("Hajdú" = surname). Email
   local is also surname.firstname. Corrected → "Patrik Hajdú" (repo owner
   hajdu-patrik confirms). Same class as bank #27's German `lastname.firstname`.
3. **Abbreviated FIRST name in email local** — `al.taseff@gmail.com` → "Al
   Taseff" but git display name = "Aleksandar Tasev" (also note stylized `ff`
   in email vs `v` in real surname). `pav.denchev@gmail.com` → "Pav Denchev" but
   display name = "PavelDenchev" → "Pavel Denchev". Not auto-fixable; manual
   correction from git display name. (Bank #27 covered abbreviated SURNAME; this
   is abbreviated FIRST name.)
4. **Single-word display name (surname-only git config)** — `shaina <gera.shaina
   @gmail.com>`: display name is just the lowercase first name "shaina", email
   local "gera.shaina" is surname.firstname → corrected "Shaina Gera".
   `prysiazhna <olha.prysiazhna@gmail.com>`: display name is just the surname →
   "Olha Prysiazhna" was already correct (firstname.surname email order).

**Note on status column:** the enrichment daemon is actively consuming these
rows — most flipped from `new` to `processing`/`no_contact_found` within seconds
of insert. Rejects still use `SET status='rejected'` (never DELETE).

**Next candidates (verify via list_mined_repos.py before use):**
Pharmacy repos still unmined (bank #27 flagged thin yield): `LalanaChami/
Pharmacy-Mangment-System`, `syedibrahim/Pharmacy-Management-System`,
`MusheAbdulHakim/Pharmacy-management-system`. Also surfaced-but-unmined:
`himanshugoyal77/salon_booking_app` (60★), `DilshanDe/Salon-Booking-App`,
`blaard/Salonek` variants, `MohammadAftabAlam/calma-salon`, `Khusinov/BookingApp2`,
`shivamvk/Snipped-Mobile`, `rifqieh/salon_booking_app`, `MSubham06/HappyPaws`(done),
`deerborg/VeterinaryManagementAPI`, `georgewangchn/VetVoice`, `ba138/nanny_fairy_admin`.
