# FEC Campaign Finance Bulk Import

## Source

Federal Election Commission publishes individual contribution data for every election cycle:
`https://www.fec.gov/files/bulk-downloads/{year}/indiv{year[-2:]}.zip`

Available years: 2026, 2024, 2022, 2020, 2018, 2016, 2014, 2012, 2010, 2008

## Data Format

Pipe-delimited text file inside ZIP. Key columns (0-indexed):

| Index | Field | Notes |
|-------|-------|-------|
| 7 | NAME | "LAST, FIRST" format |
| 8 | CITY | |
| 9 | STATE | Two-letter code |
| 11 | EMPLOYER | |
| 14 | AMOUNT | Donation amount |

## Import Strategy

The files are large (2026: 1.7GB, 2024: 4.2GB, 2022: 5.2GB). Best approach:

### Step 1: Extract to CSV (stream from ZIP)

```python
import csv
with zipfile.ZipFile(zip_path) as z:
    csv_in = z.namelist()[0]
    with z.open(csv_in) as f_in, open(csv_path, 'w', newline='') as f_out:
        writer = csv.writer(f_out)
        writer.writerow(['first_name','last_name','city','state','occupation','amount'])
        
        for line_bytes in f_in:
            line = line_bytes.decode('latin-1')
            parts = line.split('|')
            if len(parts) < 15: continue
            
            state = parts[9].strip()
            name = parts[7].strip()
            city = parts[8].strip()[:100]
            employer = parts[11].strip()[:200]
            amount = parts[14].strip()
            
            if not name or len(name) < 3: continue
            
            # Fix "LAST, FIRST" -> "First Last"
            if ',' in name:
                np = name.split(',', 1)
                name = f'{np[1].strip()} {np[0].strip()}'
            
            first = name.split(' ', 1)[0][:200] if ' ' in name else name[:200]
            last = name.split(' ', 1)[1][:200] if ' ' in name else ''
            
            writer.writerow([first, last, city, state, employer, amount])
```

### Step 2: COPY to PostgreSQL

```python
# Direct COPY — CSV columns match table columns
subprocess.run([
    'psql','-U','user','-d','database','-c',
    "\\\\copy people.people (first_name,last_name,city,state,occupation,extra_data) "
    "FROM '/tmp/data.csv' WITH (FORMAT csv, HEADER true, FORCE_NULL (occupation));"
], timeout=600)

# Tag the source
subprocess.run([
    'psql','-U','user','-d','database','-c',
    "UPDATE people.people SET source = 'fec_donor_2024', "
    "sources = ARRAY['fec_donor','fec_2024'] "
    "WHERE source IS NULL AND state IS NOT NULL AND state != '';"
], timeout=300)
```

### Performance Notes

- 2026 cycle: 1.7GB download, 25M rows, 397K MN donors
- 2024 cycle: 4.2GB download, 57M rows, 960K MN donors
- 2022 cycle: 5.2GB download, 63M rows (all states)
- COPY is MUCH faster than INSERT — use COPY for bulk loads
- Always set a long timeout (600s+) for the COPY step
- State filter can be applied during extraction (save disk space) or in PG

## Common Failures

1. **Wrong state field index**: State is at index 9, NOT index 3.
2. **\\\\copy in multi-statement psql**: Fails — use standalone `\\\\copy` call.
3. **Temp table session scope**: Must be created and used in the same `psql -c` call.
4. **Timeout**: Large files need 600s+ timeout on the COPY subprocess.
5. **Duplicate inserts**: `ON CONFLICT DO NOTHING` prevents duplicates if re-running.
