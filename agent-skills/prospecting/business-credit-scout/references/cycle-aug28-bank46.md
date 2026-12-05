# Cycle Aug 28 — Bank #46 (MSP/IT-Service/Security Monitoring)

**Date:** 2026-08-28
**Script:** `scripts/credit_scout_github_bank46.py`
**Theme:** Web hosting control panels + Security monitoring/Threat intel + Network/IT monitoring

## Bank Composition (9 repos cloned)

| Repo | Category | Author Lines | Status |
|------|----------|--------------|--------|
| froxlor/froxlor | Hosting CP | 6,554 | OK |
| serghey-rodin/vesta | Hosting CP (VestaCP fork) | 5,233 | OK |
| cloudpanel-ce/cloudpanel | Hosting CP | **CLONE_FAIL: REPO_GONE** | Failed |
| Security-Onion-Solutions/securityonion | SOC Platform | 19,543 | OK |
| TheHive-Project/TheHive | Incident Response | 4,486 | OK |
| MISP/MISP | Threat Intel Sharing | 31,400 | OK |
| librenms/librenms | Network Monitoring | 23,740 | OK |
| Cacti/cacti | Network Graphing | 17,787 | OK |
| munin-monitoring/munin | Server Monitoring | 9,880 | OK |
| oetiker/SmokePing | Latency Monitoring | 1,517 | OK |

**Total unique valid emails:** 2,112
**Founder-grade candidates (grade≥2):** 428
**Inserted (MAX_INSERT=10):** 10
**Skipped (exists/err):** 49

## Results — All Grade 3 (Surname-in-Domain)

| ID | Name | Email | Grade |
|----|------|-------|-------|
| 274430724 | James French | frenchie@frenchie.id.au | 3 |
| 274430729 | Giovanni Panozzo | giovanni@panozzo.it | 3 |
| 274430730 | Krisztian Ivancso | github-ivan@ivancso.net | 3 |
| 274430731 | Graham Williamson | graham@williamsonsinc.id.au | 3 |
| 274430732 | Hans Graaff | hans@degraaff.org | 3 |
| 274430733 | James Droste | james@droste.im | 3 |
| 274430734 | James French | james@fresh.id.au | 3 |
| 274430735 | Jan Skalny | jan@skalny.sk | 3 |
| 274430736 | Nicolai Langfeldt | janl@langfeldt.net | 3 |
| 274430737 | Joachim Tingvold | joachim@tingvold.com | 3 |

## Key Observations

1. **cloudpanel-ce/cloudpanel REPO_GONE** — repo deleted/private; removed from future banks.
2. **Security Onion (19.5K) + MISP (31.4K) + LibreNMS (23.7K)** are the mega-repos in this vein — rich founder-grade pools (MSPs, MSSPs, security consultants, independent operators).
3. **All 10 inserts = Grade 3** (surname in email domain) — strongest owner signal. Zero grade-2 (first.last@free-mail) made the cut.
4. **JUNK_EXTRA additions for this vein** (added to bank46 script): `froxlor`, `vesta`, `vestacp`, `cloudpanel`, `securityonion`, `security`, `thehive`, `thehiveproject`, `misp`, `librenms`, `cacti`, `munin`, `smokeping`, `oetiker` — prevents project-name-as-surname false positives.
5. **Follow-up potential:** 418 grade≥2 candidates remain in cache (`/tmp/bizcredit_repos46`). `credit_scout_followup_harvest.py` can harvest the tail at zero re-clone cost.
6. **Un-mined follow-up veins** (from SKILL.md): `netdata/netdata`, `checkmk/checkmk`, `sentry/self-hosted` — still in MSP/IT-service class.

## Combined with Freshpass (Dev.to)

Same cron cycle also ran `credit_scout_freshpass.py`:
- HN intent pass: 655 unique authors → 0 inserts (pool saturated)
- Dev.to pass: 85 unique authors → **2 inserts** (Rajender Arya, Vin Patel)
- **Total this cycle: 13 prospects** (exceeds 5–10 target)

## Files
- `scripts/credit_scout_github_bank46.py` — bank script (imports v3 filters, ThreadPoolExecutor for parallel clone/log)
- `scripts/credit_scout_freshpass.py` — freshpass script (HN intent + Dev.to article scan)
- Cache dir: `/tmp/bizcredit_repos46/` (9 repos, ephemeral — survives until /tmp cleanup)