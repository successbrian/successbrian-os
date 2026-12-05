# Cycle Aug 25 cron #2 — Bank #41 (observability pass 2 + messaging + BI + DMS + fresh ERP/CRM + association)

**Result:** 9 inserted → 9 clean (all grade-3, surname-in-personal-domain).
Ids 266799292–266799300. Zero rejects, zero junk. 3 additional top-12 candidates
skipped (email already in DB).

## Bank #41 repos (all verified NEW via list_mined_repos.py)

| Repo | Author lines | Category |
|------|-------------|----------|
| rabbitmq/rabbitmq-server | 89,169 | messaging (independent operators) |
| grafana/mimir | 27,522 | observability |
| grafana/loki | 17,200 | observability |
| grafana/k6 | 12,213 | load-testing (independent consultants) |
| evidence-dev/evidence | 10,965 | BI-as-code (agency/consultant) |
| zeromq/libzmq | 9,496 | messaging |
| grafana/alloy | 8,904 | observability (OTel collector) |
| grafana/tempo | 6,102 | observability |
| grafana/oncall | 5,483 | incident mgmt |
| lsfusion-solutions/mycompany | 2,396 | SMB ERP/CRM |
| sismics/docs | 1,129 | DMS |
| cbouvat/oasso | 1,018 | association membership |
| mariusandra/insights | 787 | self-hosted BI |
| bevuta/pepa | 595 | DMS |
| jonashellmann/everydocs-core | 296 | DMS |
| redragon1985/redragon-erp | 155 | SMB ERP |
| adam-p/danforth-east | 121 | association membership |

**Mining stats:** 3,149 unique valid emails → 727 founder-grade (grade>=2) →
top-12 processed → 9 inserted (3 already in DB), all grade-3.

## Inserted leads (all grade-3, git-log-grep verified name↔email)

| id | name | email |
|----|------|-------|
| 266799292 | Aaron Linville | aaron@linville.org |
| 266799293 | Theo Rey | account@reyth.dev |
| 266799294 | Adam Strawson | adam@adamstrawson.com |
| 266799295 | Alan Edwardes | alan@alanedwardes.com |
| 266799296 | Alexey Solodkiy | alexey@solodkiy.by |
| 266799297 | Anders Ingemann | anders@ingemann.de |
| 266799298 | Andraž Bajt | andraz@bajt.me |
| 266799299 | Andrea Scarpino | andrea@scarpino.dev |
| 266799300 | Andreas Gerstmayr | andreas@gerstmayr.me |

## Lessons / notes

- **Observability pass 2 (bank #38's recommendation) delivered** — grafana/loki,
  grafana/tempo, grafana/mimir, grafana/alloy, grafana/k6, grafana/oncall all
  cloned clean (no timeouts, no dead repos). mimir = 27.5K author lines, highest
  of the grafana family. Confirms bank #38's "observability is a rich
  founder-grade pool" thesis.
- **`account@` local-part on a surname-domain is a founder-grade keeper, not a
  role address.** `account@reyth.dev` → git name "Theo REY" (surname "Rey" in
  domain "reyth.dev") = grade-3. `account` is NOT in ROLE_PREFIXES, so
  `valid_email` admits it; the surname-in-domain check then correctly scores it
  grade-3. This is the `mail@`-exemption logic extended: a personal-name domain
  rescues a role-ish local part. Do NOT add `account` to ROLE_PREFIXES blindly —
  it would drop founder-grade leads on personal domains.
- **rabbitmq/rabbitmq-server = 89K author lines, the largest repo mined to date.**
  Still produced clean grade-3 leads, re-confirming bank #37/#38's "community
  independence (not repo size) drives founder-grade yield" lesson. No clone
  timeout (unlike ClickHouse — rabbitmq's history is large but cloneable).
- **Accented name preserved correctly:** "Andraž Bajt" (ž) inserted with the
  accent intact (split_name does not ASCII-normalize; only name_from_about does).
  No dedup concern on a fresh insert.

## Next-cycle candidates (unverified — run list_mined_repos.py first)

- observability pass 3: grafana/synthetic-monitoring-agent, grafana/dskit,
  grafana/grafana-plugin-sdk (libraries — skip), open-telemetry/* (corporate)
- BI pass 2: apache/superset, lightdash/lightdash, tobymao/sqlglot (corporate-ish)
- messaging pass 2: apache/kafka, apache/pulsar, apache/flink (corporate-heavy)
- DMS pass 2: docspell/docspell, paperless-ngx/paperless-ai (paperless core mined)
- MSP/PSA: SuperOps not OSS; NetBox/netbox (net-infra), ITFlow/itflow (MSP)
