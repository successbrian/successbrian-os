# Cycle Aug 24 cron #8 — Bank #36 (telecom pass 2 + DB operators + net-infra)

**Result:** 9 inserted → 8 clean (1 rejected post-insert). Ids 263535267–263535275
(263535267 rejected). All grade-3 (surname-in-personal-domain).

## Bank #36 repos (all verified NEW via list_mined_repos.py)

| Repo | Author lines | Category |
|------|-------------|----------|
| OpenSIPS/opensips | 33,692 | SIP proxy (telecom pass 2) |
| sippy/rtpproxy | 5,390 | RTP media proxy (telecom) |
| signalwire/freeswitch | 40,109 | software switch (telecom/MSP) |
| percona/percona-server | 412,733 | MySQL fork (DB operators) |
| vitessio/vitess | 69,853 | DB scaling (DB operators) |
| apache/trafficserver | 24,333 | HTTP cache (net-infra) |
| haproxy/haproxy | 28,589 | LB/reverse proxy (net-infra) |
| openresty/openresty | 1,918 | Nginx/Lua (net-infra) |

**Mining stats:** 2,350 unique valid emails → 291 founder-grade (grade>=2) →
top-12 processed → 9 inserted (3 already in DB), 1 rejected post-insert.

## Inserted leads (all grade-3, grep-verified name↔email)

| id | name | email | repo |
|----|------|-------|------|
| 263535268 | Alex Williams | alex@alexwilliams.ca | haproxy |
| 263535269 | Alex Zorin | alex@zorin.id.au | vitess |
| 263535270 | Alexander Medvednikov | alexander@medvednikov.com | vitess (V lang creator) |
| 263535271 | Andrea Cocito | andrea@cocito.eu | vitess |
| 263535272 | Arnout Engelen | arnout@engelen.eu | haproxy |
| 263535273 | Benjamin Cremer | bc@benjamin-cremer.de | freeswitch |
| 263535274 | Ben Langfeld | ben@langfeld.me | freeswitch |
| 263535275 | Camilo Lopez | camilo@camilolopez.com | vitess |

## Rejected

| id | name | email | reason |
|----|------|-------|--------|
| 263535267 | Andy Diamondstein | adiamondstein@adiamondstein-macbookpro.roam.corp.google.com | Google employee laptop git config (corporate-internal hostname) |

## Lessons / notes

- **Corporate-laptop hostname trap (NEW):** `adiamondstein@adiamondstein-macbookpro.roam.corp.google.com`
  is a Google employee's local git config — the `-macbookpro` hostname + `.roam.corp.`
  internal domain. founder_grade returned 3 because the surname `diamondstein`
  appears in the hostname, but this is an employee, not a business owner.
  **Fix landed in `valid_email`:** block any `.corp.` segment and any
  `.google.com` subdomain. General pattern to watch: `firstname@firstname-<device>.roam.corp.<bigco>.com`.
- **Telecom pass 2 confirmed rich** — but this bank's yield came mostly from
  **vitess + haproxy + freeswitch** (DB operators + net-infra), not the SIP
  siblings (OpenSIPS/RTPProxy). DB operators (Percona/Vitess) and net-infra
  (HAProxy/TrafficServer) are high-signal founder-grade pools.
- **Alexander Medvednikov** (V programming language creator, alexander@medvednikov.com)
  surfaced from vitess — genuine founder, strong owner signal.
- **percona-server is a 412K author-line mega-repo** — thin founder-grade yield
  (mostly enterprise-employee company domains, grade 0), consistent with the
  bank #12/#14 mega-repo lesson. Prefer mid-size repos.

## Next-cycle candidates (unverified — run list_mined_repos.py first)

- opensips-cli / sipwise (SIP tooling)
- postgres/postgres, cockroachdb/cockroach (DB operators — fresh)
- caddy, envoyproxy/envoy (net-infra — fresh)
- nginx/nginx, nghttp2/nghttp2 (net-infra)
- valkey-io/valkey, redis/redis (DB operators)
