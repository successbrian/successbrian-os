# Cycle Report — Aug 14 Cron #3 (lending/fintech/bookkeeping/ERP bank #3)

## Result
- **27 net-new leads** (1 junk caught post-insert → marked rejected), source=credit-scout, tag=business_credit.
- Methods run: HN email-phrase sweep (2 leads), v3 intent queries (0), freshpass+Dev.to (1),
  github bank2 re-mine (2), github bank3 fresh (23).

## Bank #3 (fresh — lending/fintech/bookkeeping/ERP)
invoiceninja/invoiceninja, crater-invoice/crater, frappe/erpnext, dolibarr/dolibarr,
tryton/tryton, openMF/web-app, openMF/community-app, moov-io/moov, firefly-iii/firefly-iii,
beancount/beancount, kimai/kimai, kresusapp/kresus, akaunting/akaunting,
ledgersmb/LedgerSMB, xeroapi/xero-node, waveaccounting/waveapp.
(4 clone failures — GitHub credential prompt on hledger/oscar/killbill/moov/wave — skip.)

## High-signal founders captured
- Cédric Krier (ced@b2ck.com) — Tryton core dev / B2CK (French ERP consulting)
- Nicolas Évrard (nicoe@b2ck.com) — Tryton core / B2CK
- Benjamin Bouvier (benjamin@bouvier.cc) — Kresus (personal finance) author
- Adrià Caubet (atarroja@kopen.es) — Dolibarr contributor
- Emanuel Castillo (emanuel.castillo@fintecheando.mx) — fintech (Mexico)

## Lower-priority (keep, rank below founders)
- Xero employees: Sangeet Joy, Vignesh Kennadi (x2), Chris Mitchell (xero.com), Saxon Bruce
- Students: Shubham Kumar (sst.scaler.com), Devansh Vashisht (nsut.ac.in)
- Dev/agency employees: Jorge Torres (automattic.com), Łukasz Adamczyk (getvendo.com)

## Junk caught (1)
- **Yangbai Xero** (yangbai.xero@gmail.com) — name_from_email_local split "yangbai.xero"
  → surname "Xero" (brand). Marked rejected. Added `xero`,`wave`,`quickbooks`,`automattic`,
  `thoughtworks`,`fintecheando`,`vendo` to BRAND_WORDS in credit_scout_v3.py.

## Notes
- HN pool (sweep + v3 intent + phrase) is fully saturated: 1717+642+409 authors → 2 leads.
  GitHub repo mining is now the dominant yield source for business-credit.
- Next fresh bank: `topic:lending`, `topic:microfinance`, `topic:fintech` GitHub search
  (openMF already tapped — try `moov-io/moov` via git:// if https auth prompt persists,
  or `openbankproject`, `finos/*` org repos).
- `.ac.in` / `.sst.scaler.com` / `.edu` student emails pass valid_email (only `.ac.uk`/`.edu.au`
  blocked). Consider adding `.ac.in`, `.ac.nz`, `scaler.com` to the education-TLD block.
