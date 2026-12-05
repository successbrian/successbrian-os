# Intel Hashes Table Schema

## Table: `intel_hashes`

Deduplication table for the Intelligence Aggregator. Stores SHA-256 hashes of ingested content to prevent duplicate processing.

**Note:** The column is `content_hash`, NOT `hash_id`.

```sql
CREATE TABLE intel_hashes (
    id SERIAL PRIMARY KEY,
    content_hash VARCHAR(64) NOT NULL UNIQUE,
    source_url TEXT,
    source_type VARCHAR(50),
    inserted_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE INDEX idx_intel_hashes_url ON intel_hashes(source_url);
```

## Usage

```python
import hashlib

def generate_hash(source_url, content_preview):
    return hashlib.sha256((source_url + content_preview[:200]).encode('utf-8')).hexdigest()

# Check for duplicates
cur.execute("SELECT 1 FROM intel_hashes WHERE content_hash = %s", (data_hash,))
is_dup = cur.fetchone() is not None

# Store new hash
cur.execute("""
    INSERT INTO intel_hashes (content_hash, source_url, source_type, inserted_at)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (content_hash) DO NOTHING
""", (data_hash, source_url, source_type, datetime.now(timezone.utc)))
```

## Pitfall
Using `hash_id` instead of `content_hash` will cause `UndefinedColumn` errors. The column was originally named `hash_id` in early drafts but was renamed to `content_hash` to match the actual schema.