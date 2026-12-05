# sbos Python Package — The Reusable Core (Jul 28, 2026)

## Origin
Ecosystem had ~223 scripts with massive code duplication. Name scoring in 3 places, metro detection in 4 places, DB connections copy-pasted everywhere. Brian: "if our ecosystem is doing it repeatedly, it needs to be a python system"

## Architecture
/home/successbrian/sbos/
├── __init__.py
├── db.py            # from sbos.db import people_db, eco_db, query
├── goals.py         # from sbos.goals import create, get_orphans
├── metro.py         # from sbos.metro import tier, is_target, threshold_for
├── intel.py         # from sbos.intel import capture, categorize, detect_patterns
├── people/
│   ├── __init__.py
│   └── names.py     # from sbos.people.names import score
└── tests/
    └── __init__.py

## Key Principle
Every shared function lives ONCE in sbos. Scripts shrink from 200+ lines to 50 lines of business logic. No more copy-pasted DB connections. No more duplicated name scoring. Import from sbos or don't write the script.

## Usage Pattern
Before: 40 lines of boilerplate per script
```python
import psycopg2
DB = "dbname=people_unified host=localhost..."
def score_name(first, last): ...  # 50 lines copied everywhere
```

After: 5 lines, business logic only
```python
from sbos.people.names import score as score_name
from sbos.goals import create as create_goal
from sbos.intel import capture as capture_intel
```
