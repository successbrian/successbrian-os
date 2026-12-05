# FEC Bulk Data Loading

The Federal Election Commission publishes campaign contribution data for all 50 states going back to 1980.

## Files

| Cycle | URL | Size | MN Donors |
|-------|-----|------|-----------|
| 2026 | indiv26.zip | 1.7 GB | ~398K |
| 2024 | indiv24.zip | 4.2 GB | ~961K |
| 2022 | indiv22.zip | 5.2 GB | unknown |
| 2020 | indiv20.zip | 5.8 GB | unknown |
| 2018+ | indiv18.zip etc | varies | unknown |

## Key Field Indexes (pipe-delimited CSV)

```
[0] CMTE_ID
[7] NAME (LAST, FIRST format)
[8] CITY
[9] STATE
[10] ZIP_CODE
[11] EMPLOYER
[12] OCCUPATION
[14] TRANSACTION_AMT
```

## Loading Pattern

```python
# 1. Download full ZIP
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=600)
with open('/tmp/file.zip', 'wb') as f:
    while True:
        chunk = resp.read(1024*1024)
        if not chunk: break
        f.write(chunk)

# 2. Extract and stream to CSV (filter by state or keep all)
with zipfile.ZipFile('/tmp/file.zip') as z:
    csv_name = z.namelist()[0]
    with z.open(csv_name) as f_in, open('/tmp/output.csv', 'w', newline='') as f_out:
        writer = csv.writer(f_out)
        writer.writerow(['first_name','last_name','city','state','occupation','amount'])
        for line_bytes in f_in:
            parts = line_bytes.decode('latin-1').split('|')
            state = parts[9].strip()
            # Filter or keep all

# 3. COPY into PostgreSQL (fast — use \copy, not INSERT)
psql -U user -d db -c "\\copy people.people (first_name,last_name,city,state,occupation,extra_data) FROM '/tmp/output.csv' WITH (FORMAT csv, HEADER true, FORCE_NULL (occupation));"

# 4. Tag source  
UPDATE people.people SET source = 'fec_donor_2024', sources = ARRAY['fec_donor','fec_2024'] WHERE source IS NULL AND state IS NOT NULL;
```

## Pitfalls

- **STATE is at index 9**, not 3. Checking the wrong index silently finds 0 records.
- **`\copy` is a psql meta-command** — only works in standalone psql calls, NOT inside multi-statement `-c` strings. Use separate psql calls.
- **Temp tables are session-specific** — CREATE TEMP TABLE in one psql call doesn't exist in the next. Do loads in a single psql session.
- **Massive files** — 2024 file is 4.2GB zipped (~57M records all states). Need patience.
- **Use `\copy` for bulk** — row-by-row INSERT takes hours. `\copy` loads 960K rows in seconds.
- **No unique constraint** — duplicates can happen. Either add ON CONFLICT logic or clean up after.
- **JSONB extra_data** — build with jsonb_build_object() or json.dumps() with proper escaping. Single quotes in JSON need doubling.
