# clone33 Quality Guard Lessons — Sep 7, 2026

## Email Validation Edge Cases

- `.local` domains blocked by `BAD_EMAIL_SUBSTR`; `dom_ok()` must gate before EMAIL_PROVIDERS allowlist since some `.local` addresses passed `valid_email()` before the dom_ok gate.
- Anonymized git hex local-parts: `len(local) >= 6 and all(ch in '0123456789abcdef' for ch in local)` catches entries like `bcf8c9f2@opayq.com`. Ensure every future clone script includes this gate.
- Plus-address surname artifact: `agrothberg+pimcore@gmail.com` → parse produced surname "Pimcore" (company name). Rule: strip `+tag` in email local-part BEFORE name splitting: `local = local.split('+')[0]`.

## Name Resolution Fallbacks

- When `is_real_name()` returns `None` (display name contains NON_NAMES like `admin`, `support`, `team`, or BRAND_TOKENS like `github`, `gitlab`), `parse_email_local()` is the fallback. Requires: `local.split('+')[0]`; `parts = [p for p in re.split(r'[._\-]+', local) if p and len(p) >= 2 and p.isalpha()]`; `len(parts) == 2 and len(parts[0]) < 13 and len(parts[1]) < 13`; `is_name_word(fn) and is_name_word(ln) and fn.lower() != ln.lower()`.
- **3-part display names**: "Muhammad Athhar Kautsar" → "Muhammad Kautsar" (first + final surname). "Miriam Alarbaji Alsayegh" → "Miriam Alsayegh". "Alfonso Montero López" → surname is `Montero`, NOT final `López` (email local `amontero` reveals paternal surname).
- **Handle-revealed first name**: When git display name is a handle (digit suffix, e.g., `Cyril59310`) and email local is `surname.firstname`, flip the parse. The handle confirms "Cyril" is the given name.
- **Same-person multi-email name-dedup**: When one person has both `clement.rivet@gmail.com` and `clement@canal-web.fr`, merge by re-pointing the 2nd email to the surviving person row + `status='rejected'` the orphan. Never DELETE non-`new` rows.

## Repo Pre-filtering (before clone)

- **Student/hackathon repo guard**: Before cloning, fetch repo topics and **SKIP any repo whose topics contain** student/hackathon markers: `gssoc, ssoc, swoc, kwoc, dwoc, jwoc, hackathon, girlscript, gsoc, codepeak`. Also skip any repo whose description matches `college|university|graduation|final year|class project|coursework|assignment|bootcamp|app academy|school project`. A repo with stars >> committer yield (29★ but 70 committers) is a hackathon smell — real owner-operator repos have 1-5 committers.
- **Large BPO corporate domain distinction**: `benjamin.bernard-bouissieres@ipexia.com` (Ipexia = French BPO, ~1500 employees) = employee, reject. Small agency/owner domains (`ivaldi.nl`, `formaweb.com.br`, `tgm-au.com`) are the OWNER themself = KEEP; only LARGE company domains are employees = reject. Add `ipexia.com` to `CORPORATE_DOMAINS`.
- **Edu/gov domain generalization**: Reject `'.edu.' in dom` OR `dom.endswith('.edu')` OR `'.ac.' in dom` OR `dom.endswith('.ac')`. Also add known academic domains: `ruhr-uni-bochum.de`, `concordia.ca`, `bfh.ch`, `queensu.ca`. Keyword heuristic: `university`, `uni-`, `-uni`, `college`, `school`, `alumni`, `alum.`. **Do NOT use bare** `'ac.'`/`'edu.'` substrings — `'ac.'` falsely matches `tac.com`.

## Same-Person Multi-Email Dedup

- **Budget for high reject ratio**: On popular repos, ~82% of unique emails fail a filter. Expect many duplicates across repos from the same person.
- **Dedup strategy**: Use `(lower(first_name), lower(last_name))` as secondary key after `lower(email)` dedup. When same person has multiple emails, merge by re-pointing the 2nd email to the surviving person row + `status='rejected'` the orphan. Never DELETE non-`new` rows.

## Clone33-Specific Observations

- **10-repo target achieved** with 23 curated niche-vertical repos (plumbing, barber, coffee shop, detailing, POS, locksmith, print shop, etc.)
- **Clean rate ~55%**: 10 clean prospects from ~19 unique solo-repo committers, far above the ~20% clean rate of popular-repo rounds.
- **Corporate domains still slip**: `nashtechglobal.com` (NashTech Global = BPO/thousands of employees) passed via Indian solar repo. Add to `CORPORATE_DOMAINS` before fresh lists.
- **Handle-only git name reversal**: Committer name was just the handle `will-clitheroe5`, so parse fell back to email local `clitheroe.will` → inserted "Clitheroe Will" (reversed). Rule: when git name is a handle and email local is `surname.firstname`, cross-check the repo-owner handle to fix the order.
- **Leading-digit email local = throwaway/spam**: `08.essays.update@icloud.com`. Rule: reject any email whose local part starts with a digit: `if local[0].isdigit(): return False`. Low false-positive rate.
- **3-part name where middle surname matches email**: `Bruno Cordeiro da Silva <bcordeiro.dev@gmail.com>` parsed to "Bruno Silva" (first + final surname), but email local `cordeiro` matches the middle surname → the person actually goes by `Bruno Cordeiro`. Rule: when email-local surname matches a middle name token, prefer it over the final surname.