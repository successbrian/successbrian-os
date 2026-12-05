# Tier 73 — Aug 24, 2026 cron #5 (fifth run same day)

11 prospects inserted (IDs 263349675–263349685). Fifth same-day run after Tier 69 (26), 70 (10), 71 (7), 72 (4).
5 of 16 clean candidates were sibling dupes (romerfranco, mohamed.lotfi.benabderrahmane,
lapahuamankledybert, d69barrion, miyamdsabbiir) — ~31% overlap.

## Method

- `created:>2026-08-21` **3-day window** (today-only is fully mined by 4 sibling runs). Fresh terms NOT
  yet swept today: `fx`(20)/`gold-price`(25)/`gold-investment`(1)/`gold-invest`(1)/`forex-calculator`(5)/
  `pip-calculator`(4)/`lot-size`(6)/`lot-calculator`(2)/`forex-analysis`(5)/`xauusd-analyzer`(0)/
  `gold-scout`(0)/`currency-trading`(4) + canonical re-run `forex`/`mt5`/`xauusd`. 146 relevant candidates.
- 🔑 `fx` bare term is PRODUCTIVE again on a fresh window (20 relevant) — the 95%-spam verdict applies
  to the saturated today-window; a wider window resurfaces real fx repos. `gold-price` also high-count
  (25) with real metal-trader individuals.

## Inserted (name | email | repo)

| Name | Email | Repo |
|------|-------|------|
| Kamran Rashid | kamran974@gmail.com | KamranRashids/forex-ai-system |
| Yasir Abdullah | yasirabdullah0212@gmail.com | AI-MONSTER-FX |
| Danu Irawan | danuirawan9110@gmail.com | Danier_fx |
| Peter Kibande | peterkibandefx001@outlook.com | forex-king |
| Maxim Serov | maxim.serov4@gmail.com | maxser0v/multimodal-gold-price-prediction |
| Reece Bridle | reecebridle@gmail.com | maxser0v/multimodal-gold-price-prediction (co-author) |
| Ayush Malani | ayush.malani.90@gmail.com | GSAT |
| Omar Ismail | omarismail2772008@gmail.com | gold-price-bot |
| Hazem Ahmed | hazem.hox@gmail.com | gold-prices-eg |
| Arnaud Nelor | arnaudnelor@gmail.com | ai-forex-algorithmic-trading |
| Ibrahim Abdalhadi | ibrahimabdalhadi168@gmail.com | AHED-IBRAHIM-FOREX-AI- |

## Name-inference patterns (durable)

- `KamranRashids` handle → "Kamran Rashid" (drop trailing plural/possessive 's').
- `yasirabdullah0212` → "Yasir Abdullah" (drop trailing birth digits).
- `lapahuamankledybert` (git "lapa huaman kledybert") → **"Kledybert Lapa Huaman"** — Peruvian:
  email order is surname-first (Lapa Huaman = dual Quechua surnames), given name Kledybert = LAST token;
  reorder to given-first for insert.
- `peterkibandefx001@outlook.com` + handle `peterkibande254-fx-20001` → "Peter Kibande" (254 = Kenya
  dial code, "fx" = niche keyword, both embedded in local-part; strip them).
- `maxim.serov4@gmail.com` + git "Max Serov" → "Maxim Serov" (email local-part authoritative for full
  given name over the shortened git name).
- `hazem.hox@gmail.com` + git "Hazem Ahmed" → "Hazem Ahmed" (git name authoritative over odd/hox
  local-part).
- `ibrahimabdalhadi168` handle+email vs repo title "AHED-IBRAHIM-FOREX-AI" → **repo name is a project
  title, NOT the author name**; trust handle+email ("Ibrahim Abdalhadi"). Distinct from the name/email
  MISMATCH skip.
- `medamineel77` (git "AmineELB") → SKIP — surname starts "El B…" but never resolves to a clean token.

## Skips this cycle

- `charanseelam@example.com` (fake), `vedkanani@veds-Laptop.local` (fake .local),
  `jamshid-ghorbani`/`abtolus`/`muhammadfudailramadhani` (noreply-only), `8233718@student.uowdubai.ac.ae`
  (student ID), `ZulkyAV`→HRManajement@outlook.com (generic + single name), `teetawad`/`abdureyu987`/
  `nejashm24`/`daehyeon6814`/`Théo`/`K1riT0N` (single-name handles, no surname).
