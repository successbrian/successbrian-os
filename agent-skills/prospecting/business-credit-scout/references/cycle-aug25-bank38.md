# Cycle Aug 25 cron — Bank #38 (DB operators + net-infra + observability/analytics pass 4)

**Result:** 12 inserted → 12 clean (all grade-3, surname-in-personal-domain).
Ids 265230503–265230514. Zero rejects, one capitalization correction
(`Mclennon` → `McLennon` to match canonical git display name).

## Bank #38 repos (all verified NEW via list_mined_repos.py)

| Repo | Author lines | Category |
|------|-------------|----------|
| MariaDB/server | 306,165 | DB operator (foundation + independent) |
| grafana/grafana | 94,113 | observability (independent consultants) |
| scylladb/scylladb | 66,875 | DB operator |
| influxdata/influxdb | 54,912 | DB operator (time-series) |
| apache/cassandra | 33,285 | DB operator |
| dbeaver/dbeaver | 30,153 | DB tool |
| etcd-io/etcd | 29,364 | net-infra |
| prometheus/prometheus | 20,722 | observability |
| nats-io/nats-server | 16,931 | net-infra |
| minio/minio | 12,677 | object storage |
| timescale/timescaledb | 9,376 | DB operator |
| traefik/traefik | 6,889 | net-infra |
| coredns/coredns | 5,146 | net-infra |
| ClickHouse/ClickHouse | — | REMOVED — clone timed out >500s |

**Mining stats:** 8,626 unique valid emails → 1,661 founder-grade (grade>=2) →
top-12 processed → 12 inserted (0 already in DB, 0 rejected).

## Inserted leads (all grade-3, grep-verified name↔email)

| id | name | email | repo |
|----|------|-------|------|
| 265230503 | Aaron Kirkbride | aaron@aaronkirkbride.com | — |
| 265230504 | Aaron Roydhouse | aaron@roydhouse.com | — |
| 265230505 | Aaron Sowry | aaron@sowry.nz | — |
| 265230506 | Aaron Morton | aaron@the-mortons.org | — |
| 265230507 | Adam Simpson | adam@adamsimpson.net | — |
| 265230508 | Adam Zegelin | adam@zegelin.com | — |
| 265230509 | Akeem McLennon | akeem@mclennon.com | — |
| 265230510 | Alex Antonov | alex@antonov.ws | — |
| 265230511 | Alex Bikfalvi | alex@bikfalvi.com | — |
| 265230512 | Alex Greenbank | alex@greenbank.org | — |
| 265230513 | Alex Pardoe | alex@pardoe.io | — |
| 265230514 | Alex Polvi | alex@polvi.net | — |

## Lessons / notes

- **ClickHouse/ClickHouse clone times out and CRASHES the whole run (CRITICAL).**
  `git clone --filter=blob:none --no-checkout` on ClickHouse exceeded the 500s
  subprocess timeout; the `TimeoutExpired` exception was UNCAUGHT and propagated
  out of `clone_one()`, killing `main()` before the candidate-processing/insert
  phase ran — losing all 13 already-completed repos' in-memory `seen` state.
  **Fix applied to bank38.py:** (a) wrap clone + git-log subprocess calls in
  try/except TimeoutExpired → return CLONE_TIMEOUT/LOG_TIMEOUT; (b) reuse an
  already-cloned repo if `<dest>/.git` exists; (c) drop `shutil.rmtree(workdir)`
  in `main()` so cached clones survive a crash. Retire ClickHouse from future
  banks (it's corporate-heavy anyway — low grade-3 yield, same class as
  percona/cockroach).
- **MariaDB/server = 306K author lines is the largest repo mined to date** —
  still produced clean grade-3 leads, confirming bank #37's lesson that
  community *independence* (not repo size) drives founder-grade yield.
- **Observability (grafana/prometheus) is a rich founder-grade pool** — same
  independent-consultant profile as postgres/redis. Worth a dedicated pass-2
  (loki, tempo, mimir, alloy, opentelemetry) next cycle.

## Next-cycle candidates (unverified — run list_mined_repos.py first)

- grafana/loki, grafana/tempo, grafana/mimir, grafana/alloy (observability)
- open-telemetry/opentelemetry-collector (observability — corporate-ish)
- pingcap/tidb, oceanbase/oceanbase, cockroachdb/cockroach (DB — corporate-heavy)
- envoyproxy/envoy (net-infra — corporate-heavy)
- apache/kafka, apache/pulsar, apache/flink (streaming — corporate-heavy)
- zeromq/libzmq, rabbitmq/rabbitmq-server (messaging)
- sqlite/sqlite (tiny — skip), etcd-io/bbolt (library — skip)
