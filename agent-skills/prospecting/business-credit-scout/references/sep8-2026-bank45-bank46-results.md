# Sep 8, 2026: Business Credit Scout Bank45 & Bank46 Run

## Summary
- Ran credit_scout_github_bank45.py (web hosting control panels, server admin, security monitoring)
- Ran credit_scout_github_bank46.py (continuation of MSP/IT-service/self-hosted infra)
- Used credit_scout_followup_harvest.py on existing clones (no new inserts due to prior saturation)

## Bank45 Results
- Cloned/reused: ajenti/ajenti, hestiacp/hestiacp, cockpit-project/cockpit, Combodo/iTop, greenbone/openvas, realclouds/rport (failed), webmin/webmin, netdata/netdata (timeout), portainer/portainer, fogproject/fogproject, wazuh/wazuh, checkmk/checkmk (timeout)
- Total unique valid emails: 1949
- Founder-grade candidates (grade>=2): 354
- Inserted: 10 (due to MAX_INSERT cap, all likely already existed in DB)
- Skipped: 10 (exists/err)

## Bank46 Results
- Cloned/reused: cloudpanel-ce/cloudpanel (failed), TheHive-Project/TheHive, serghey-rodin/vesta, froxlor/froxlor, oetiker/SmokePing, Security-Onion-Solutions/securityonion, munin-monitoring/munin, MISP/MISP, librenms/librenms, Cacti/cacti
- Total unique valid emails: 2122
- Founder-grade candidates (grade>=2): 432
- Inserted: 10 new prospects (see inserted IDs 288829716-288829726)
- Skipped: 109 (exists/err)

## Followup Harvest
- Ran credit_scout_followup_harvest.py on /tmp/bizcredit_repos* (14 cached clones)
- Total unique valid emails: 370
- Founder-grade candidates (grade>=2): 83
- Inserted: 0 (all already existing in DB)
- Skipped: 83 (exists/err)

## Notes
- Many repositories from bank45 were reported as REPO_GONE or CLONE_TIMEOUT; suggest verifying repo availability before investing clone time.
- Bank46 yielded fresh founder-grade leads; indicates continued value in monitoring specific verticals.
- Followup harvest zero insert confirms that existing clone caches are exhausted for new leads at current quality threshold; consider lowering grade threshold or expanding to new verticals for additional yield.