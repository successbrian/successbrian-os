# Bandwidth & Resource Projections

## Per-Check Data Usage

Measured June 13, 2026 via /proc/net_dev differential:

| Tool | Per check | 50K run | Notes |
|------|-----------|---------|-------|
| Holehe | ~500 KB | ~25 GB | 121 HTTP requests to social/service sites |
| Maigret | ~250 KB | ~12.5 GB | 50 profile lookups on top sites |
| Combined | ~750 KB | ~37.5 GB | Full 45K email backlog across 2 machines = ~19 GB each |

## Monthly Bandwidth Guide

| Service | Per month | Notes |
|---------|-----------|-------|
| MSV scrapers (16 on Zero) | ~90-100 GB | Rough projection based on 85-day counters |
| Holehe + Maigret after initial backlog | ~7-10 GB | ~300 new emails/day × 750 KB |
| Total Zero VPS | ~100-110 GB | Under 11% of Hostinger 1TB cap |
| Total Alpha | ~500-600 GB | Includes scrapers, scouts, all daemons |

## The Real Bottleneck Is Not Bandwidth

Holehe and maigret are both network-bound (HTTP requests to external sites), not CPU, RAM, or bandwidth bound. Adding more instances on the same IP triggers rate limits faster, not throughput improvement. The effective constraint is **clean IP count**, not bandwidth cap.

## Temperature / Resource Reference

| Metric | Zero (Hostinger 4 vCPU, 16GB) | Alpha (Comcast, 8+ cores) |
|--------|-------------------------------|---------------------------|
| CPU load | 3.0-3.5 on 4 cores (78% util) | TBD |
| Memory used | ~8.2/15.6 GB (47%) | TBD |
| Disk used | ~79/193 GB (41%) | TBD |
| Temp (normal range) | 40-65°C | TBD |
| Alert threshold | >80% disk/mem, load >6, temp >80°C | Same |
