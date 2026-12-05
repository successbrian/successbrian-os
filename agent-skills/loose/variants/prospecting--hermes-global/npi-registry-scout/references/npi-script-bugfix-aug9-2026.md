# NPI Script Bug Fix — Aug 9, 2026

## Bug

`scripts/npi-fresno-discovery-v2.py` line 142 references an undefined variable `last_name`:

```python
if not first_raw or not last_name:
    continue
```

## Fix

Change `last_name` to `last_raw`:

```python
if not first_raw or not last_raw:
    continue
```

## Workaround

In cron mode, copy the script to `/tmp/` and apply the fix before running:

```bash
cp /home/successbrian/.hermes/profiles/oliabo-nashville/skills/prospecting/npi-registry-scout/scripts/npi-fresno-discovery-v2.py /tmp/npi-fresno-discovery-v2.py
sed -i 's/if not first_raw or not last_name:/if not first_raw or not last_raw:/' /tmp/npi-fresno-discovery-v2.py
python3 /tmp/npi-fresno-discovery-v2.py
```

## Verified Result

After fix, the script successfully inserted 8,130 new Fresno metro NPI leads into `oliabo_nashville` pipeline in a single cycle.