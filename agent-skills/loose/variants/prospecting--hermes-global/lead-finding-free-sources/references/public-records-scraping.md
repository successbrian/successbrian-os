# Public Records Lead Sources (June 12, 2026 Discovery)

## FEC Campaign Finance — Largest Nationwide Donor Database

**URL:** `https://www.fec.gov/data/receipts/individual-contributions/`
**Bulk download:** `https://www.fec.gov/files/bulk-downloads/2026/indiv26.zip` (1.7GB)

**Format:** Pipe-delimited CSV inside ZIP. 24 files (1980-2026 election cycles).
**Fields:** `CMTE_ID|NAME|CITY|STATE|ZIP|EMPLOYER|OCCUPATION|DATE|AMOUNT`

**Strategy:** Download to temp disk, open with zipfile.ZipFile, iterate lines, filter to target state.
```python
import urllib.request, zipfile, io
url = "https://www.fec.gov/files/bulk-downloads/2026/indiv26.zip"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
resp = urllib.request.urlopen(req, timeout=600)
with open("/tmp/indiv26.zip", "wb") as f:
    while True:
        chunk = resp.read(1024*1024)
        if not chunk: break
        f.write(chunk)
with zipfile.ZipFile("/tmp/indiv26.zip") as z:
    with z.open(z.namelist()[0]) as f:
        for line_bytes in f:
            line = line_bytes.decode('latin-1')
            parts = line.split('|')
            if len(parts) >= 4 and parts[3].strip() == 'MN':
                # Convert "LAST, FIRST" to "First Last"
                name = parts[1].strip()
                if ',' in name:
                    np = name.split(',', 1)
                    name = f"{np[1].strip()} {np[0].strip()}"
                city = parts[2].strip() if len(parts) > 2 else ""
                # Insert as lead
```

**Name format:** `LAST, FIRST` — must reverse to `First Last`.

**Volume:** ~22M contributions per election cycle. ~700K MN donors in 2026 file alone.

**Tag:** `source='mn_public_records'`, `metadata->>'record_type'='donor'`

## MN Business Filings

**URL:** `https://mblsportal.sos.state.mn.us/`
**Type:** Web search (no bulk download)
**Strategy:** Search by city, extract business names from results.

## MOMS Marriage System

**URL:** `https://moms.mn.gov/`
**Type:** Web search
**Strategy:** Marriage license applicant names by county.

## Hennepin County Property Records

**URL:** `https://propertyinformation.hennepin.us/`
**Type:** Web search
**Strategy:** Property owner names by city search.
