# Mantis-3 Thermal Management Implementation

Created `/home/mantis-3/temp_throttle.py` - a dynamic scraper manager that scales processes based on CPU temperature.

## Key Pattern
Thermal-aware process management via periodic sampling:
```python
import subprocess
import time

def get_temp():
    result = subprocess.run(['sensors'], capture_output=True, text=True)
    for line in result.stdout.split('\n'):
        if 'Tctl' in line or 'temp1' in line and 'CPU' in line:
            return float(line.split('+')[1].split('°')[0])
    return 0

# Scale scrapers based on temp
if temp < 75:
    scraper_count = 4
elif temp < 80:
    scraper_count = 3
elif temp < 85:
    scraper_count = 2
else:
    scraper_count = 1
```

## Configuration Values (Haswell i7-4790)
- Safe zone: <75°C = full capacity (4 scrapers)
- Warning zone: 75-80°C = reduce to 3 scrapers  
- Critical zone: 80-85°C = reduce to 2 scrapers
- Emergency: >85°C = reduce to 1 scraper, consider SearXNG instead

## Deployment Notes
- Added to MANTIS-3-GUIDE.md under "Running Scrapers with Thermal Throttling"
- Script monitors every 30 seconds and adjusts scraper count
- Designed for CPU-only coordinator nodes (no GPU heat interference)
- 6-port NIC allows dedicated connections to each of 4 scrapers + upstream/downstream