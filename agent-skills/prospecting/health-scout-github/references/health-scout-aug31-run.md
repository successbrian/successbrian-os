# Health Scout — Aug 31 run (altair cron, peptide tail + semaglutide)

## Result
**7 net-new people / 7 emails.** 12 raw commit authors → 2 email dupes (Hasnain Ali
drhasnainalii@gmail.com, Ardit Mishra amishra7599@gmail.com) + same-person multi-email
collapses (Lee Sherriff ×2, Dave Barkan ×3). DB 1939→1946 people, 1888→1895 emails.

## Angles mined (git clone --depth 50, zero core API, sort=stars per_page=8)
- `peptide+stack` p7,p8 → 8+8 repos, yielded
- `peptide+protocol` p7,p8 → 8+8 repos, yielded
- `peptide+reconstitution` p7 → 4 repos (p8 EMPTY)
- `semaglutide+tracking` p2 → 0 repos (EMPTY — vein exhausted)

## Leads inserted
| Name | Email | Vein |
|------|-------|------|
| Mengtao Sun | msun@unmc.edu | peptide stack (UNMC academic) |
| Yasaman Behzadipour | ybehzadipour@gmail.com | peptide bioactivity ML |
| Lee Sherriff | lee.sherriff1984@hotmail.com | biohack-gold (biohacker) |
| Sharvil Malik | sharvilmalik23@gmail.com | pepmaxxing |
| Victor Gomez | vnovusnation@icloud.com | peptide-tracker |
| Dave Barkan | davebarkan@gmail.com | Novartis scientist, drp-clusters |
| Chris Vincent | cvincent253@gmail.com | peptide-scheduler |

## Saturation status (CONFIRMED)
`peptide+reconstitution` p8 EMPTY, `semaglutide+tracking` p2 EMPTY. The peptide/GLP-1 pool
is effectively exhausted. Expect ≤2-4 net-new/run; **rotate this cron to a fresh niche
imminently.**

## Insert pitfall RE-CONFIRMED (RETURNING id two-line output)
`psql -t -A -c "INSERT ... RETURNING id"` prints TWO lines: the id **and** `INSERT 0 1`.
A naive `.isdigit()` on the raw stdout fails — the person row WAS inserted, but the
email-pairing step aborted silently, leaving orphan people with no email. This is the
same bug as `references/db-insert-pitfalls.md`, hit again by writing a fresh inline
insert script instead of the documented pattern.
**Fix:** fetch the id back with `SELECT id ... ORDER BY id DESC LIMIT 1` and pair emails
in a separate step, OR take `stdout.splitlines()[0]` of the RETURNING output.

## Bad-email filter catches (new shapes)
- `info@honestmistywindowrepairs.co.uk` — unrelated business email on a peptide repo
  (real personal email was the other address; keep only the personal one).
- `barkada1@c02w80alhtd8.na.novartis.net` — corporate MacBook hostname
  (`@<hostname>.<subdomain>.<corp>.<tld>`), undeliverable. Same class as `.local` /
  `.mynetworksettings.com`, but a different shape (real corp domain + device hostname).
  When a person has multiple emails, prefer the personal gmail/hotmail/icloud over
  `@<corp>.com` work addresses and hostname-shaped internal addresses.
