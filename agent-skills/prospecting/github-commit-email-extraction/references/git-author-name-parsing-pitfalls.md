# Git Author Name Parsing Pitfalls (business-credit clone3, Aug 31 2026)

Source: `scout_credit_clone3.py` run — 15 fresh SMB repos (restaurant-POS, booking,
HR/payroll, IT-asset, ecommerce, CRM), 1018 unique committer emails → 10 fresh
prospects. Two `parse_name` bugs surfaced and were caught by an ad-hoc unit test,
NOT the main insert path (the DB rows had to be hand-corrected before the script fix).

## 1. Surname-first git author names get reversed

French/Latin committers write `Debusschere Alexandre` (surname first). A naive
`parts[0]/parts[-1]` split stores fn=Debusschere, ln=Alexandre — reversed.

Detection heuristic (add to `parse_name` before the plain split):

```python
local = email.split('@')[0].lower()
if (parts[-1].lower() == local and parts[0].lower() != local and len(local) >= 2):
    fn, ln = parts[-1], parts[0]   # surname-first -> swap
else:
    fn, ln = parts[0], parts[-1]
```

- `Debusschere Alexandre` + `alexandre@common-services.com` → Alexandre Debusschere ✓
- Guard `parts[0].lower() != local` prevents flipping correct-order names:
  `Emiliano Gabrielli` + `albert@faktiva.com` → Emiliano Gabrielli ✓ (local "albert"
  matches neither token, so no swap).

## 2. All-caps surnames

`Alban DEFLANDRE` → `DEFLANDRE` stored as-is. Normalize before return:

```python
if ln.isupper() and len(ln) > 1:
    ln = ln.capitalize()   # DEFLANDRE -> Deflandre
```

## 3. Repo committer email mining is single-use

Re-running a shallow `--depth 200 --single-branch --no-checkout` clone of the SAME
repo list yields ~0 net-new contacts — committer emails don't churn fast enough to
re-mine. Each cron cycle needs a FRESH repo list. When a niche's repo bank is
exhausted, pivot to a NEW vertical rather than deepening the same repos
(business-credit moved ERP/invoicing/accounting → restaurant-POS/booking/HR-payroll/
IT-asset/ecommerce/CRM). Keep a running list of already-mined repos to avoid
accidental re-clones.

## 4. Plus-address (`+tag`) local-part produces a fake surname (clone6, Aug 31 2026)

A committer using a Gmail plus-address (`base+tag@gmail.com`) with a handle/garbage
git name breaks `parse_name` two ways:

- **Garbage handle + `+tag` → company/product-name surname.** Raw git author was
  `laticrete-pimcore` (a concatenated handle, not a name) with email
  `agrothberg+pimcore@gmail.com`. The email-local fallback split on `[._\-+]`, so
  `+pimcore` became the surname → stored "Agrothberg Pimcore" (a company name as
  surname). **Fix:** strip the plus-tag BEFORE name splitting:
  `local = local.split('+')[0]`. Then `agrothberg` is a single token → no name → skip.

- **Sort-order slot consumption.** In a `sorted(by_email.items())` insert loop the
  plus-address `local+tag@` sorts BEFORE the base `local@` (ASCII `+`=43 < `@`=64).
  So the garbage-derived name is processed first and consumes the target slot, while
  the REAL person (`base@domain`) is skipped or already in the DB. When a plus-address
  yields a garbage name, check the base email (`local` before `+`) — the real person
  is often already captured, and the garbage row is a duplicate variant to delete.

**Ground-truth check:** re-clone just that one repo (`--filter=blob:none --depth 200
--single-branch --no-checkout`) and grep the raw `git log --format='%an|%ae'` for the
email to see the ACTUAL raw author name. `agrothberg+pimcore@gmail.com` → raw name
`laticrete-pimcore`; the real person `Alex Rothberg <agrothberg@gmail.com>` was
already in the DB from an earlier cycle.

## Verification pattern

Always unit-test `parse_name` with a tiny importlib script BEFORE trusting the
insert path — the DB write happens downstream of name parsing, so a bad name only
shows up post-insert and must be hand-corrected. Assert these cases:

1. surname-first caught  (`Debusschere Alexandre` + `alexandre@…` → Alexandre Debusschere)
2. all-caps normalized   (`Alban DEFLANDRE` → Alban Deflandre)
3. correct-order preserved (`Emiliano Gabrielli` + `albert@…` → Emiliano Gabrielli)
4. lowercase-handle email-local fallback (`ale rimoldi` + `ale.rimoldi@…` → Ale Rimoldi)
5. plus-address + handle yields NO name (`laticrete-pimcore` + `agrothberg+pimcore@…` → None, not "Pimcore")
