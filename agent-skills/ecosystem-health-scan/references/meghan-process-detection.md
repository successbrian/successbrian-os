# Meghan Process Detection (Sep 17 2026)

## The Pattern
`systemctl is-active meghan-alpha` can show `inactive (dead)` while `meghan-alpha-kilocode` IS running.

## Detection (reliable, 3 signals)
1. `ps aux | grep meghan` — check ALL meghan processes
2. `ps aux | grep kilocode` — check kilocode processes
3. Outbox timestamps: `SELECT MAX(created_at) FROM public.successbrian_outbox WHERE agent IN ('meghan','meghan-alpha')`

## False Positive
`meghan-alpha` service stopped does NOT mean Meghan is dead. `meghan-alpha-kilocode` is a separate instance. Always cross-check with outbox timestamps before declaring Meghan offline.

## Stale Detection
If meghan outbox MAX(created_at) is >6h old AND no meghan process is running → Meghan truly idle/inactive.