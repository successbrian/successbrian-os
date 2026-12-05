# Bank #44 — Aug 25 cron #5 (business-credit-scout)

**Theme:** MSP / IT-service-provider / self-hosted infrastructure. Business-owner-
facing software — MSP owners, IT consultants, web agencies, and independent
operators who run their own tech businesses. Fresh vein (no overlap with banks
#2-#43, all 12 verified NEW via list_mined_repos.py).

**Result:** 9 clean grade-3 leads inserted (ids 267538923–267539931, 1 skipped as
already-existing). All 9 are grade-3 (surname-in-personal-domain, the strongest
founder-grade owner signal). 10th candidate (Andreas Scherbaum was #9; the skipped
one was the next in sort order) already in DB via email-dedup.

**Repos (all NEW):**

| Repo | Author lines | Notes |
|------|-------------|-------|
| zabbix/zabbix | 128583 | enterprise monitoring (largest this bank) |
| passbolt/passbolt_api | 33918 | enterprise password manager |
| Icinga/icinga2 | 18230 | monitoring (Nagios fork) |
| coollabsio/coolify | 17626 | self-host PaaS / deployment |
| Ylianst/MeshCentral | 10125 | remote management (MSP) |
| Dokploy/dokploy | 6981 | self-host PaaS |
| modoboa/modoboa | 6404 | self-hosted email |
| vrana/adminer | 5925 | single-file DB admin |
| amidaware/tacticalrmm | 4919 | MSP RMM |
| dani-garcia/vaultwarden | 3072 | self-host password manager |
| caprover/caprover | 1975 | self-host PaaS |
| rustdesk/rustdesk-server | 489 | remote desktop |

**Stats:** 2268 unique valid emails → 410 founder-grade (grade>=2) → 9 inserted
(10-cap; 1 already in DB). zabbix (128K author lines) is the richest single pool
but corporate-heavy; passbolt + icinga + coolify + meshcentral drove the clean
grade-3 yield.

**Leads inserted (all grade-3 surname-in-domain):**
aaron@charcoalstyles.com (Aaron Styles), adam@kusmierz.be (Adam Kusmierz),
albert@peschar.net (Albert Peschar), alex@furculita.net (Alexandru Furculita),
alex@renoki.org (Alex Renoki), alexandru@theserban.com (Alexandru Serban),
andras@kende.com (Andras Kende), andre.sousa@andresousa.pt (Andre Sousa),
andreas@scherbaum.biz (Andreas Scherbaum).

**Junk/trap notes:** None — every inserted lead is a clean first.last-on-own-domain
founder. New brand tokens added to JUNK_EXTRA (meshcentral/tacticalrmm/rustdesk/
zabbix/icinga/vaultwarden/passbolt/modoboa/coolify/caprover/dokploy/adminer).

**Follow-up veins (still un-mined, candidate for bank #45+):** netdata/netdata
(monitoring, huge), rustdesk client repos, checkmk/checkmk, sentry/self-hosted,
grafana-adjacent (oncall already mined), mattermost-adjacent already mined.
MSP/IT-service vein is deep — meshcentral + zabbix + icinga + passbolt all still
have untapped grade-3 pools beyond the 10-cap.
