# Sep 9 2026 — Cache Harvest Run Results

## Run Command
```bash
python3 credit_scout_followup_harvest.py 10 '/tmp/bizcredit_repos4*'
```

## Cache State
- **20 cached clones** discovered across banks #45 and #46
- Total: ~300K commit author lines processed
- Repos: Combodo/iTop, ajenti/ajenti, checkmk/checkmk, cockpit-project/cockpit, fogproject/fogproject, greenbone/openvas, hestiacp/hestiacp, netdata/netdata, portainer/portainer, wazuh/wazuh, webmin/webmin, Cacti/cacti, MISP/MISP, Security-Onion-Solutions/securityonion, TheHive-Project/TheHive, froxlor/froxlor, librenms/librenms, munin-monitoring/munin, oetiker/SmokePing, serghey-rodin/vesta

## Results
- **3,890 unique valid emails** extracted
- **749 founder-grade candidates** (grade ≥2)
- **10 inserted** (net-new, max_insert=10)
- **128 skipped** (already exists / error)

## Inserted Prospects (all Grade 3 — surname matches email domain)

| ID | Name | Email | Grade |
|----|------|-------|-------|
| 288842299 | Nikolay Samokhvalov | github2@samokhvalov.com | 3 |
| 288842301 | Jeremy Rossi | jeremy@jeremyrossi.com | 3 |
| 288842302 | Jonas Dorel | jonas@dorel.me | 3 |
| 288842303 | Jonas Meller | jonas@meller.nu | 3 |
| 288842304 | Jonas Pfenniger | jonas@pfenniger.name | 3 |
| 288842305 | Justin Dray | justin@dray.be | 3 |
| 288842306 | Kamil Kieliszczyk | kamil@kieliszczyk.net | 3 |
| 288842307 | Kevin Branch | kevin@branchnetconsulting.com | 3 |
| 288842308 | Lars Kaltefleiter | lars@kaltefleiter.org | 3 |
| 288842309 | Lars Karlitski | lars@karlitski.net | 3 |

## Key Observations
1. **HN-based approaches dead**: `credit_scout_hn_broad.py` found 41 emails but 0 valid names; `credit_scout_showhn.py` hit GitHub API rate limit (230 authors, 0 prospects)
2. **Cache harvest is the active path**: Zero re-clone cost, processes full commit history, founder_grade gate works
3. **Grade 3 = highest confidence**: surname appears in email domain (e.g., `samokhvalov` in `samokhvalov.com`)
4. **All 10 inserted with `source='credit-scout'`, `tags=['business_credit']`, `status='new'`**

## Next Actions
- Run harvest again with higher `max_insert` to work through 749 candidates
- Consider adding more repo caches (banks #47, #48, #49)
- Monitor for cache staleness — delete `/tmp/bizcredit_reposNN` only when repo retired