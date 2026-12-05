# Example: Bus Report Script Changes for Daily Brief and Ref Tag Integration

This file shows the key changes made to `/home/successbrian/.hermes/scripts/bus_report.py` to integrate with the daily brief and ref-tag system.

## Changes Made

### 1. Added Insert to `daily_brief_news` Table
```python
# Insert into daily_brief_news for the daily brief
sql(
    f"INSERT INTO public.daily_brief_news "
    f"(category, title, url, created_at) "
    f"VALUES ('bus_report','{title_esc}','internal://bus_report',NOW())",
    EC_DB
)
```

### 2. Added Ref Tag Creation
```python
# Create a ref tag for the bus report
import hashlib
from datetime import datetime, timezone
now_tz = datetime.now(timezone.utc)
ref_id = hashlib.sha256(f"{title_esc}{now_tz.isoformat()}".encode()).hexdigest()[:16]
sql(
    f"INSERT INTO public.ref_tags "
    f"(ref_id, agent, topic, message_text, importance, priority, status, created_at) "
    f"VALUES ('{ref_id}','altair','bus_report','{detail_esc[:500]}','high',1,'pending',NOW())",
    EC_DB
)
```

### 3. Preserved Existing Knowledge Bridge Inserts
The original knowledge_bridge inserts to `altair` and `meghan` remain unchanged.

### 4. Important Notes
- The `detail_esc` variable contains the escaped report text (single quotes doubled).
- The `title_esc` variable contains the escaped title (e.g., "☕ Bus Report — Wed Sep 02").
- The ref tag uses a SHA256 hash of the title and timestamp for uniqueness, truncated to 16 characters.
- The ref tag message_text is truncated to 500 characters to prevent overly large rows.
- These inserts occur just before the knowledge_bridge inserts, ensuring they run even if the knowledge_bridge inserts fail.