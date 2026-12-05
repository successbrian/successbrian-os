# Cycle Aug 24 cron #9 — Bank #37 (DB operators + net-infra + telecom pass 3)

**Result:** 12 inserted → 12 clean (all grade-3, surname-in-personal-domain).
Ids 263760385–263760396. Zero rejects, zero corrections.

## Bank #37 repos (all verified NEW via list_mined_repos.py)

| Repo | Author lines | Category |
|------|-------------|----------|
| postgres/postgres | 104,272 | DB operator (independent hackers) |
| redis/redis | 20,846 | DB operator |
| valkey-io/valkey | 22,029 | DB operator (Linux Foundation fork) |
| caddyserver/caddy | 5,376 | net-infra (founder Matt Holt) |
| nghttp2/nghttp2 | 9,470 | net-infra |
| nginx/nginx | 9,831 | net-infra |
| opensips-cli/opensips-cli | — | DEAD (auth prompt) |
| sipwise/sipwise-cfg | — | DEAD (auth prompt) |

**Mining stats:** 1,658 unique valid emails → 322 founder-grade (grade>=2) →
top-12 processed → 12 inserted (0 already in DB, 0 rejected).

## Inserted leads (all grade-3, grep-verified name↔email)

| id | name | email | repo |
|----|------|-------|------|
| 263760385 | Andy Davies | ad@andydavies.net | nghttp2 |
| 263760386 | Alessandro Ghedini | alessandro@ghedini.me | nghttp2 |
| 263760387 | Andrew Hamon | andrew@hamon.cc | caddy |
| 263760388 | Andrew Steinborn | andrew@steinborn.me | valkey |
| 263760389 | Bas Westerbaan | bas@westerbaan.name | nghttp2 |
| 263760390 | Ben Burkert | ben@benburkert.com | nghttp2 |
| 263760391 | Bilal Husain | bilal@bilalhusain.com | valkey |
| 263760392 | Bill Glover | bill@billglover.co.uk | postgres |
| 263760393 | Kris Jurka | books@ejurka.com | postgres |
| 263760394 | Brendan Heinonen | brendan@heinonen.co | caddy |
| 263760395 | Brian Hammond | brian@brianhammond.com | redis |
| 263760396 | Bruce Momjian | bruce@momjian.us | postgres |

## Lessons / notes

- **postgres/postgres is a 104K-author-line mega-repo but STILL yields clean
  grade-3 founder leads** — unlike percona-server (412K, thin), the PostgreSQL
  core + contributor base is dominated by independent consultants/founders with
  personal domains (Bruce Momjian, Kris Jurka, Bill Glover all surfaced clean).
  Counterexample to the "mega-repo = junk flood" lesson: it's not repo SIZE
  that determines founder-grade yield, it's whether the community is
  independent-founders (postgres) vs enterprise-employees (percona/cockroach).
- **`opensips-cli/opensips-cli` and `sipwise/sipwise-cfg` are DEAD** (auth
  prompt = repo gone/private/renamed). Retire from future banks. This kills the
  last two telecom pass-3 candidates — the telecom pool (bank #35/#36/#37) is
  now exhausted.
- **DB operators confirmed rich** (bank #36 vitess/percona → bank #37
  postgres/redis/valkey all produced clean grade-3 leads). Remaining un-mined
  DB-operator candidates: cockroachdb/cockroach (corporate-heavy, expect thin),
  and the bank #36 note's envoyproxy/envoy + nghttp2 (nghttp2 done here).

## Next-cycle candidates (unverified — run list_mined_repos.py first)

- cockroachdb/cockroach (DB operator — likely corporate-thin)
- envoyproxy/envoy (net-infra — corporate-heavy)
- pingcap/tidb, oceanbase/oceanbase (DB operators)
- mariadb/server, percona/percona-xtradb-cluster (DB operators)
- scylladb/scylladb, apache/cassandra (DB operators)
- mozilla/gecko-dev (too large — skip)
- antirez/smallchat, redis/redis-doc (tiny — skip)
