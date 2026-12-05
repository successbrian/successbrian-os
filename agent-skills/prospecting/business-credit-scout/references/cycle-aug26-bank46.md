# Cycle Aug 26 — Bank #46 (hosting CPs + security/threat-intel + IT monitoring)

**Theme:** Continuation of the MSP/IT-service/self-hosted infra vein (banks #44/#45).
Fresh repos — web hosting control panels (Froxlor, VestaCP fork, CloudPanel),
security monitoring / threat intel (Security Onion, TheHive, MISP), and
network/IT monitoring (LibreNMS, Cacti, Munin, SmokePing). Committers are web
hosts, MSPs, MSSPs, security consultants, and independent operators — founder-grade.

**Result: 19 clean grade-3 leads inserted** (ids 269252526–269252556, minus the 1
rejected below), all surname-in-personal-domain. Two passes over the same cached
clones: pass 1 = 10 inserts (1 later rejected), pass 2 = 10 inserts.

## Bank composition

| Repo | Status | Author lines |
|------|--------|--------------|
| froxlor/froxlor | ok | 6,551 |
| serghey-rodin/vesta | ok | 5,233 |
| cloudpanel-ce/cloudpanel | **REPO_GONE** | — |
| Security-Onion-Solutions/securityonion | ok | 19,525 |
| TheHive-Project/TheHive | ok | 4,486 |
| MISP/MISP | ok | 31,398 |
| librenms/librenms | ok | 23,717 |
| Cacti/cacti | ok | 17,770 |
| munin-monitoring/munin | ok | 9,880 |
| oetiker/SmokePing | ok | 1,517 |

## DEAD-owner notes (retire from future banks)

- `cloudpanel-ce/cloudpanel` — auth-prompt gone (deleted/renamed/private)

## Rejected (post-insert correction)

- **Alexandre Parriel** (`aparriel@aparriel.mrc.cossi.internet`, id 269252535) —
  `.internet` is NOT an IANA TLD; `mrc.cossi.internet` is an internal lab hostname
  (COSSI/CNRS). Marked `status='rejected'`. Added `.internet` to the
  `valid_email` unreachable-domains block in `credit_scout_v3.py` (same class as
  the bank #45 `.intra.` fix).

## Notes

- 2,113 unique valid emails → 430 founder-grade candidates (grade>=2). 20 inserted
  (19 clean + 1 rejected). **~410 candidates remain un-inserted** in the cached
  clones at `/tmp/bizcredit_repos46` — a follow-up pass (re-run
  `credit_scout_github_bank46.py`, which iterates the full sorted list and breaks
  after the net-new cap) harvests more with zero re-clone cost.
- The insert loop in bank #46 uses the FULL-list iteration + break pattern (bank
  #45 follow-up lesson) — safe to re-run for follow-ups; email-dedup skips the
  already-inserted rows.

## Next candidates (un-mined, same vein)

- Hosting CP: `hestiacp/hestiacp` ecosystem modules, `Froxlor` forks, `IspManager`,
  `Virtualmin` (note: `webmin/webmin` already mined bank #45)
- Security: `opensiem` (no GitHub org), `wazuh` ruleset forks, `Suricata`,
  `Zeek`, `Velociraptor`
- Monitoring: `Prometheus exporters`, `Icinga director`, `Uptime Kuma`
  (`louislam/uptime-kuma`), `netdata` plugins
