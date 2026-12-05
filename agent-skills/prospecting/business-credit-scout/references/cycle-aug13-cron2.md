# Cycle Report — Aug 13 (business-credit-scout cron)

## Result
- **11 verified leads** (real first+last name + valid pending email), all net-new (0 duplicates).
- Source: HN Algolia email-phrase search + HN profile `about` field.

## The big lesson this cycle: first pass was over-permissive

A naive first pass (comment-text email regex + handle-derived names) inserted 41 rows, of
which ~30 were junk. Root causes and the fixes that matter:

### 1. Comment-text emails include placeholders and list addresses
Searching comment bodies for "my email is" / "reach me at" returns MANY non-lead addresses:
`example@gmai.com`, `e.x.a.m.p.le@gmail.com`, `email@email.deadline.com`,
`googlegroups-manage+...unsubscribe@googlegroups.com`, `tpm-tg-signup-temporary-address@...`,
`sean@foo.bar.baz`. **Blocklist required before name resolution:**
- local/domain contains: example, exmaple, exmple, test, sample, placeholder, yourname,
  username, subscribe, unsubscribe, signup, noreply, no-reply, temporary, mailto, foo, bar,
  baz, deadline, variety, billboard
- domain: googlegroups.com, example.com, email.com, email.deadline.com, foo.bar.baz

### 2. NEVER derive a name from the HN handle alone
Handle parsing (`eventdeparture` → "Event Departure" → "Silent Partner" via brand-word
splitting; `ccrawford` → "Factory Reboot"; `devrwoody` → "Languages Php") produced
fabricated names. HN handles carry zero name signal.

### 3. HN profile `about` first-line is the reliable name source
`hacker-news.firebaseio.com/v0/user/{author}.json` → `about` field. First line is often a
real name ("Joel Parker Henderson") or "Name / Founder of X". Parse ONLY:
- first line, strip HTML tags/entities, strip trailing "email/contact/at" clauses,
- accept `words[0]`+`words[-1]` only if `valid_person_name()` passes (brand/pseudonym/role
  filters), AND skip lines containing @ / http / colon.

### 4. `first.last` email local part is the fallback name signal
Only accept when both parts are alpha, len>=2, pass plausible-name gate. `wagner.steven.j`
→ "Wagner Steven" is REVERSED (real: Steven Wagner) — prefer the `about` name over local-part
when both are available and disagree.

### 5. DELETE by person_id can hang (FK trigger + busy table)
`DELETE FROM people.emails WHERE person_id IN (...)` timed out at 180s even with
`idx_emails_person` — the RI trigger + concurrent agent load on people_unified. **Workaround:
mark, don't delete.** `UPDATE people.people SET status='junk'` and
`UPDATE people.emails SET validation_status='invalid'` are instant. Only physically DELETE
when the table is quiet.

### 6. A concurrent process mutates these rows
During this cycle another process was flipping `status` on credit-scout rows
(new → no_contact_found / enriched / junk). Don't fight it — treat `people.emails`
(validation_status='pending', email present) as the source of truth for "valid lead", not
the people.status flag.

## Verified leads (name + email)
Rishi Blockrand (rishi@blockrand.net), Huzaifa Iftikhar (huzaifaiftikhar154@gmail.com),
Anton Seidler (anton.seidler@pneumatic.app), Justin Davis (justin.davis+hn2602@regard.com),
Gabriel Hebbelinck (gabriel.hebbelinck@sevenseed.eu), Amber Auslander
(amber.auslander@matterhaul.com), Vanny Vu (vanny.t.vu@gmail.com), Harry Altman
(harry.j.altman@gmail.com), Pablo Jacobi (pablo.jacobi@pyro.cl), Davide Sicignani
(davide.sicignani@gmail.com), Michal Szafron (michal.szafron@yahoo.com).

Excluded as corporate employees (not business-owner prospects): Peter Fine
(peter.fine@recycleye.com), Clay Mcleod (clay.mcleod@stjude.org).
