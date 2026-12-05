# Cycle Aug 24 cron #7 — Bank #35 (telecom/VoIP + ticketing + fintech + ECM)

**Result:** 9 inserted (8 unique people, 1 dup merged) from 12 fresh repos.
Ids 263429391–263429399. All grade-3 (surname-in-personal-domain = strongest
owner signal).

## Bank #35 repos (all verified NEW vs list_mined_repos.py + git ls-remote)

| Repo | Author lines | Category |
|------|-------------|----------|
| bestpractical/rt | 29,003 | enterprise ticketing (IT/MSP owners) |
| FreePBX/framework | 11,409 | VoIP PBX (MSP/telecom owners) |
| asterisk/asterisk | 83,044 | VoIP platform (telecom operators) |
| kamailio/kamailio | 56,112 | SIP proxy (telecom operators) |
| jpos/jPOS | 7,511 | payment/fintech |
| easysoft/zentaopms | 131,824 | project management |
| formio/formio | 6,875 | form/automation |
| xibosignage/xibo-cms | 13,505 | digital signage (SMB owners) |
| theonedev/onedev | 7,402 | self-hosted dev/PM |
| kobotoolbox/kpi | 23,779 | mobile data collection |
| Alfresco/alfresco-community-repo | 46,008 | enterprise content management |
| nuxeo/nuxeo | 124,176 | enterprise content management |

**Mining stats:** 2,181 unique valid emails → 255 founder-grade (grade>=2)
→ top-12 by grade processed → 9 inserted, 3 skipped (already in DB).

## Inserted leads (all grade-3, post-insert grep verified name↔email)

| id | name | email | repo |
|----|------|-------|------|
| 263429391 | Vitezslav Novy | a1@vnovy.net + asterisk@vnovy.net | kamailio/asterisk |
| 263429392 | Aaron Trevena | aaron@aarontrevena.co.uk | asterisk |
| 263429393 | Alexander Bakker | ab@alexbakker.me | kamailio |
| 263429394 | Albrecht Oster | albrecht@oster.online | kamailio |
| 263429395 | Andreas Granig | andreas@granig.com | kamailio |
| 263429396 | Arcadiy Ivanov | arcadiy@ivanov.biz | kamailio |
| 263429398 | Bastian Mertgen | b.mertgen@bastian-mertgen.de | asterisk |
| 263429399 | Bernd Kuhls | bernd@kuhls.net | asterisk |

## Lessons / notes

- **Same-person multi-email duplicate (new pitfall class):** Vitezslav Novy was
  inserted TWICE — `a1@vnovy.net` (id 263429391) and `asterisk@vnovy.net`
  (id 263429397) are the same person with two personal-domain emails. The
  `insert()` email-dedup only catches exact email matches, not same-person
  multi-email. **Fix applied post-insert:** moved the second email onto the
  canonical person and `SET status='rejected'` on the dup. Watch for this in
  telecom/SIP repos where operators register multiple personal-domain aliases.
- **Telecom/VoIP is a rich founder-grade pool.** Kamailio/Asterisk/FreePBX
  committers are disproportionately self-employed integrators/operators with
  `surname-in-domain` personal domains (grade 3). This is the first telecom
  bank and it's high-signal — consider a second telecom pass (OpenSIPS, SIPp,
  Freeswitch were skipped this cycle).
- **ECM (Alfresco/Nuxeo) and ZenTao were thin for founder-grade** despite huge
  author counts — committers skew enterprise-employee (company domains, grade 0)
  and dev-heavy. They contributed candidates but none cracked the top-12.
- **Brand tokens added to JUNK_EXTRA:** bestpractical, freepbx, asterisk,
  kamailio, sipwise, jpos, zentao, zentaopms, formio, xibo, onedev,
  kobotoolbox, kobocat, alfresco, nuxeo, peppermint.

## Next-cycle candidates (unverified — run list_mined_repos.py first)

- OpenSIPS/opensips (SIP proxy, sibling of Kamailio)
- sippy/rtpproxy (RTP proxy)
- signalwire/freeswitch (telecom — bank #34 skipped as mega dev-heavy, retry if thin)
- Percona, Vitess (DB operators — fresh vertical)
- apache/trafficserver, haproxy (net-infra operators)
- discourse/discourse already mined; consider flarum-adjacent fresh forums
