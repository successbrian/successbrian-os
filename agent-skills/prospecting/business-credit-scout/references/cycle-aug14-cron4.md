# Cycle Report — Aug 14 Cron #4 (fresh bank #4: microfinance/fintech/open-banking/no-code/POS/CRM)

## Result
- **159 inserted**, 7 junk caught post-insert → **152 net quality leads** (source=credit-scout, tag=business_credit).
- HN email-phrase sweep: **0 new** (1717 authors, all saturated — confirms skill note that HN pool is dry).
- Method: fresh 18-repo GitHub bank, `--depth 150 --filter=blob:none`, `git log --all --format='%an <%ae>'`.

## Bank #4 (fresh — NOT previously mined)
apache/fineract, openbankproject/OBP-API, invoiceplane/InvoicePlane,
simpleinvoices/simpleinvoices, frappe/books, erxes/erxes, nocodb/nocodb,
baserow/baserow, tooljet/ToolJet, appsmithorg/appsmith, budibase/budibase,
uniCenta/oPOS, vikunja-io/vikunja, finos/legend-engine, zammad/zammad,
freescout-helpdesk/freescout, chatwoot/chatwoot, trytond/trytond.

## High-signal founders captured
- Simon Redfern (simon@tesobe.com) — Open Bank Project founder
- Marko Milić (marko@tesobe.com) — Open Bank Project co-founder
- Justin Kelly (justin@kelly.org.au) — Simple Invoices founder
- Nicolas Ruflin (ruflin@gmail.com) — Elastic founder
- Michael Shanks (mike@budibase.com) — Budibase founder
- Andrew Kingston (andrew@kingston.dev) — Budibase co-founder
- Martin Mckeaveney (martin@budibase.com) — Budibase co-founder/CTO
- Peter Evans (peter@baserow.io), Tsering Paljor (tsering@baserow.io) — Baserow
- Vamshi Krishna (vamshi@tooljet.com), Nakul Nagargade (nakul@tooljet.com) — ToolJet
- Eugene Rikel (erikel@limohere.com) — limo business owner
- Matt Gilchrist (matt@it4doctors.com.au) — Australian IT SMB consultant

## Junk caught (7, marked rejected)
1. `Freescout Helpdesk` (freescout.helpdesk@gmail.com) — brand+role word.
2. `Batka Officials` (batka.officials@gmail.com) — "Officials" role word.
3. `Auto Walle` (auto@sinanmohd.com) — "Auto" bot/automation prefix.
4. `Simondoll Studium` (simondoll.studium@gmail.com) — "Studium" (German "study") garbage surname.
5. `Sama Svm` (sama.svm@gmail.com) — "Svm" consonant-only abbreviation.
6. `Ajith Kv` (ajith.jaban@gmail.com) — "Kv" initial-as-surname.
7. `Sujan Mv` (sujankumar7702@gmail.com) — "Mv" initial-as-surname.

## New pitfalls discovered
1. **Consonant-only 2-char surnames** (`Kv`, `Mv`) and 3-char no-vowel (`Svm`) pass `valid_person_name`
   (which only gates 2-char FIRST names and 3-char TLD surnames). Add a consonant-only gate for
   2-3 char last names.
2. **"Auto" prefix** = automation/bot (Auto Walle). Add `auto` to JUNK_WORDS/BOT tokens.
3. **Role words as surnames** — `Officials`, `Helpdesk` (Freescout Helpdesk = brand+role). Add to BRAND_WORDS.
4. **Foreign garbage words** — `Studium` (German "study"). Add to JUNK_WORDS.

## Notes
- finos/legend-engine surfaced ~15 @gs.com / @ny.email.gs.com (Goldman Sachs) employee emails.
  Real people, but investment-bank employees — kept as lower-priority (skill precedent: keep employees, rank below founders).
- `aleeas.com` (SimpleLogin alias) emails appear — privacy relay, borderline. Left as-is.
- Next fresh bank ideas: `openmf/*` remaining repos (fineract-mobile, mobile-wallet), `erxes` already done,
  `odoo/odoo` at `--depth 200` to surface long-tail Odoo consultants/partners (high SMB value, still untapped at depth).
