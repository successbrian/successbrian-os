# Health Scout — Aug 18 Run (Cron Session)

## Summary: 10 net-new leads | 24 API calls | date-qualified search + git clone

### Run Context
- **Date:** Aug 18, 2026
- **Method:** GitHub search API date-qualified (`pushed:>2026-08-13` pass 1, `pushed:>2026-08-10` pass 2) + `git clone --depth 25` commit-email extraction (zero core API).
- **Prior state:** 738 people / 678 emails (health-scout source).
- **Result:** 10 net-new / 10 emails. DB IDs 238052910–238052919. Cumulative 748 people / 688 emails.

### Leads Inserted
| Name | Email | Angle |
|------|-------|-------|
| Anuj Tembhurne | anuj10348@gmail.com | diabetes+prediction |
| Khalifeh Basiri | khalifa7k@gmail.com | insulin+pump (Tandem t:slim simulator) |
| Itika Singhal | itikasinghal1602@gmail.com | diabetes+prediction |
| Pankaj Keshav Suryawanshi | suryawanshipankaj64@gmail.com | diabetes+prediction |
| Hemant Rajapurkar | rajapurkarhm@gmail.com | metabolic+health+app |
| Ahmed Mossad | ahmed.abdelfatah.mossad@gmail.com | diabetes+data+analysis |
| Thuan Tran | thuantran14223@gmail.com | diabetes+data+analysis (CDC BRFSS) |
| Scott Leibrand | scottleibrand@gmail.com | Nightscout cgm-remote-monitor |
| Sulka Haro | sulka@sulka.net | Nightscout cgm-remote-monitor |
| Brandon Nielsen | accounts-github@nielsenb.com | Nightscout cgm-remote-monitor |

### 🔥 KEY DISCOVERY: Nightscout contributor list NOT fully mined
`nightscout/cgm-remote-monitor` (2,808★) has 20+ commit authors, but only CORE members were captured in prior runs (Ben West, Bryan Bassett, Milos Kozak, Pete Schwamb, Scott Hanselman, Gerrit Niezen). A full `git log --format='%an <%ae>'` sweep surfaced ~13 UNMINED contributors with clean, deliverable emails:

- Scott Leibrand — scottleibrand@gmail.com
- Sulka Haro — sulka@sulka.net
- Brandon Nielsen — accounts-github@nielsenb.com
- Ingo Reitz — 9l@9lo.re
- Jörg Schömer — joerg@joerg-schoemer.de
- Daniel Scrivano — daniel@danielscrivano.com
- Marcin Juraszek — mail@marcinjuraszek.com
- Michael Kroes — michael@kroes.email
- Lennart Goedhart — lennart@omnibase.com.au
- Matthew Dawson — matthew@mjdsystems.ca
- Jakob Sandberg — jakobs@zillowgroup.com
- Daniel Cosby — daniel@northflank.com
- Jakub Kuczys — me@jacken.men

**3 captured this run; ~10 remain unmined.** The "top-5 commits per repo" approach only ever grabbed core maintainers. Next run: sweep the FULL contributor lists of the big CGM orgs (nightscout, tidepool, xDrip, OpenAPS, LoopKit) via `git log --format='%an <%ae>'` on their main repos.

### Dupes filtered (already in DB)
Steven Trawley, Roberto Pereira, Yannis Karagiannidis, Raul Montoya Cardenas, Jack Antico, Björn Lindh, Rushi Patel, Will Knight, Pablo Lucas Mora, Bart Hazen, David Mosiah + Nightscout core (Ben West, Bryan Bassett, Milos Kozak, Pete Schwamb, Scott Hanselman).

### Operational Notes
- Date-qualified search + git clone confirmed working at ~99.9% saturation, but ~40% of "fresh" authors turn out to be dupes (already-in-DB people committing to new repos).
- `git log --format='%an <%ae>'` on a big org repo (Nightscout) is the highest-yield remaining angle — mine the whole contributor list, not top-5 commits.
