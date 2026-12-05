# Cycle #1170 — fastexpert_realtor Resumption + Hygiene Actions

## What happened
- Queried `fastexpert_realtor` after it was marked retired in prior cycles.
- Returned **8 deployable real estate leads** with clean professional/personal emails from the Nashville/Antioch/Murfreesboro/Franklin metro area.
- Lead file had accumulated **29 stale `.lock` files** from prior failed cycles; cleaned them before append.
- Confirmed **DeepSeek negative balance** (`-0.35 USD`, `is_available: false`). Treated as hard stop for any enrichment work.

## fastexpert_realtor query that worked
```python
q = f"""
SELECT id, first_name, last_name, occupation, city, state, primary_email, source
FROM people.people
WHERE source = 'fastexpert_realtor'
  AND primary_email IS NOT NULL AND primary_email <> ''
  AND first_name !~ '[0-9]' AND last_name !~ '[0-9]'
  AND length(first_name) > 1 AND length(last_name) > 1
  AND id NOT IN ({id_list})
ORDER BY id DESC LIMIT 40
"""
```

## people_unified access from execute_code
- Local trust auth (`psql -d people_unified`) failed with `relation "people" does not exist`.
- Direct TCP with `memory_writer` credentials succeeded.
- Schema path is `people.people`, not bare `people`.

## Stale lock cleanup command
```bash
rm -f /home/successbrian/gotbackup-agent-output/*.lock
```

## DeepSeek balance check command
```bash
bash /home/successbrian/.hermes/profiles/real-estate-lead/scripts/check-deepseek-balance.sh
```
Returns JSON. Treat `is_available: false` or negative `total_balance` as hard stop.

## Source counts after Cycle #1170
- `fastexpert_realtor`: 74 fresh non-free after ID exclusion.
- `npi_fresno_metro`: 0 fresh non-free; remains fully depleted.
