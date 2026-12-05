# Post-Insert Verification Checklist — GitHub Bank Runs

**When:** after EVERY GitHub repo-mining bank run, immediately after `insert()`.
The founder-grade gate (grade≥2) still admits false positives that only surface by
grepping the freshly-cloned repos for each inserted email's raw author line.

**The grep:**
```bash
cd /tmp/bizcredit_reposNN
for d in */; do git -C "$d" log --all --format='%an <%ae>' | grep -i "$email"; done
```

Reconcile stored first/last against the git display name. Recurring classes
(all caught + corrected/rejected across banks #26/#27/#28):

| Class | Example | Fix |
|-------|---------|-----|
| company-name-as-surname | `denish.prolink@gmail.com` → "Denish Prolink" (prolink = repo ORG) | add org token to BRAND_WORDS; `SET status='rejected'` |
| abbreviated email-local truncating **surname** | `buddhika.ari@gmail.com` → "Ari" vs real "Ariyaratne" | `UPDATE last_name` from git display name |
| abbreviated email-local truncating **first name** | `al.taseff@gmail.com` → "Al" vs "Aleksandar Tasev"; `pav.denchev@gmail.com` → "Pav" vs "Pavel Denchev" | `UPDATE first_name` from display name (also stylized `ff`→`v`) |
| family-first name order | Hungarian `Hajdú Patrik` → "Patrik Hajdú"; German `beckmann.timo` → "Timo Beckmann" | swap first/last; email local is surname.firstname |
| role-word first name from email local | `coder.nadir@gmail.com` → "Coder" (handle) | add word to JUNK_WORDS; `SET status='rejected'` |
| single-word display name | `shaina` (first-name-only) / `prysiazhna` (surname-only) | email local supplies the missing part |
| 3-part Indonesian/Javanese names | `fariz.yoga@gmail.com` → middle name mistaken for surname | `UPDATE last_name` from full display name |
| **bot-as-a-service domain** (Aug 27 #51) | `action@synapse.bot.com` (matrix-org/synapse) — `synapse.bot.com` is a hosted bot platform, not a person. Author display name was "Action Bot". | Add `.bot.com` and `.bot.<tld>` to bad-domain list. Also reject when display name starts with a known bot token ("Action", "Reply", "Send", "Notify") AND email local matches that token. |
| **multi-label `.lan` internal TLD** (Aug 27 #51) | `atom@helium.edoceo.lan` (evergreen-library-system/Evergreen) — `.lan` is internal-network TLD, not real public domain. The single-label `.local` check catches `host.local` but misses `host.subdomain.lan`. | Extend the no-TLD check: `dom.endswith('.lan')` OR any label in `dom.split('.')` is in `{'lan','local','internal','corp','intranet'}`. |
| **single-letter-surname** (Aug 27 #51) | "Allen Br" <allen@brinkirn.xyz> (forem/forem) — `len(last)==2` with both letters capital → looks truncated or fully synthetic. | Heuristic: reject if `len(last.strip())==2 and last.strip()[0].isupper() and last.strip()[1].islower()` AND second letter is not a common single-syllable surname (Li, Le, Bo, Yu, Wu, Lu, Ho, Ma — keep these as real). |

**Corrections:** `UPDATE people.people SET first_name=...,last_name=... WHERE id=...`.
**Rejects:** prefer `SET status='rejected'` — NEVER `DELETE` (avoids enrichment-daemon
lock contention; the daemon consumes rows within seconds of insert — most flip `new` →
`processing`/`no_contact_found` immediately).

**EXCEPTION (Aug 27 #51):** If the rejection happens in the SAME cron session as the
insert AND `status` is still `'new'` (daemon has not yet picked it up), `DELETE` from
both `people.people` and `people.emails` is acceptable and produces a cleaner end state
than leaving dead `status='rejected'` rows. Bank #51 deleted 3 such rows: `action@synapse.bot.com`,
`atom@helium.edoceo.lan`, `allen@brinkirn.xyz`. **Rule of thumb:** check `status` first
— if `processing`/`enriched`/`no_contact_found`, use `SET status='rejected'`; if still
`new`, `DELETE` is fine.

**Why it matters:** bank #27 yielded 10 clean after cleanup; bank #28 yielded 11
clean after 1 reject + 4 corrections. Without the grep, "Coder Nadir", "Al Taseff",
"Pav Denchev", "Hajdú Patrik" would all be persisted as junk/mis-ordered names.
