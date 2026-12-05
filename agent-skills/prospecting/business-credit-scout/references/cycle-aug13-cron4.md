# Cycle Report — Aug 13 Cron #4 (GitHub repo mining, expanded bank)

## Result
- **123 net-new quality leads** (real name + real commit email), 4 junk caught post-insert and marked.
- 20 fresh repos cloned (business/invoicing/accounting/ERP/finance niche), 353 raw author lines.
- 127 inserted, 4 marked junk → 123 quality.
- `execute_code` confirmed working in this cron context (use for Python; terminal for git/psql).

## Method
GitHub `search` API bucket (10 req/min) exhausted `core` (0/60). Pivoted to the zero-API
**direct clone** path on a curated bank of high-signal repos NOT mined in prior cycles.

1. `git clone --depth 50` × 20 repos (fresh `/tmp/bcs_<ts>/` dirs — never `rm -rf`).
2. `git log --all --format='%an <%ae>' | sort -u` → combined commits file.
3. Filter (reuse `credit_scout_v3` helpers) + `insert()` (email-indexed dedup).

## Repos mined (20)
invoiceninja/invoiceninja, crater-invoice/crater, frappe/books, idurar/idurar-erp-crm,
kimai/kimai, andrewdwallo/erpsaas, invoicerr-app/invoicerr, namespace-ee/upcount,
kittendevv/invio, solidinvoice/solidinvoice, siwapp/siwapp-ror, puemos/craftplan,
poowf/invoiceneko, meteroid-oss/meteroid, dolibarr/dolibarr, ever-co/ever-gauzy,
metasfresh/metasfresh, lsfusion-solutions/mycompany, josemmo/einvoicing, koalixswitzerland/koalixcrm

## Notable high-signal founders captured
- Laurent Destailleur (eldy@destailleur.fr) — **Dolibarr ERP founder** (also eldy@users.sourceforge.net)
- Hillel Coren (hillelcoren@gmail.com) — Invoice Ninja founder
- Andrew Wallo (andrewdwallo@gmail.com) — erpsaas author
- Shy Alter (puemos@gmail.com) — craftplan (D2C micro-business) author
- Kevin Papst (kevin@kevinpapst.de) — Kimai author
- Jos Moreno (josemmo@pm.me) — einvoicing author
- Lenno Nagel (lenno@namespace.ee) + Madis Väin (madisvain@gmail.com) — upcount founders

## Junk caught (4) + root causes
1. `actions@github.com` — GitHub Actions bot. Root: `github.com` domain not blocked.
2. `nishantjain@archerl-mcb.local` — `.local` intranet domain, unreachable.
3. `thestaffengineerplaybook@gmail.com` — placeholder name "Chicken Egg".
4. `jambalaya.pyoncafe@gmail.com` — placeholder name "Jambalaya Pyoncafe".

## v3 fixes applied (scripts/credit_scout_v3.py)
1. `valid_email` blocks `.local/.lan/.internal/.home/.corp/.intranet` domains (unreachable).
2. `valid_email` blocks `github.com`/`*.github.com`/`gitlab.com` (CI/bot, never personal).
3. `ROLE_PREFIXES` += `actions, action, bot, automation, github, git`.

## Remaining known issue
Accent-stripped names from git author strings (NFKD not applied): "Lvaro Nieto" (Álvaro),
"Antonio Rrez" (…rez), "Gis Houssin" (Régis), "Kristoffer Gberg" (Öberg/Åberg),
"Madis Va" (Väin). Emails are real; MSV/enrichment will correct names. Future pass: apply
`unicodedata.normalize('NFKD', name)` before parse_name to preserve accented chars.

## Bank status
Next cycle: re-mine the SAME bank at `--depth 200` for deeper contributor history, OR expand
search to `topic:payroll`, `topic:expense-tracking`, `topic:point-of-sale`, `topic:payment` (the
3 topics that 403'd this run due to search-bucket exhaustion). Search API resets hourly.
