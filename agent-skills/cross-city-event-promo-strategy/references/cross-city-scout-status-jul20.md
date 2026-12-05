# Cross-City Scout Status - July 20, 2026 Verification

| Scout | Hub Status | Host | Role | Pipeline Leads | Wellness/MLM CA | Aug 15 Event |
|-------|------------|------|------|----------------|-----------------|--------------|
| oliabo-fresno | Active | alpha | scout | 137,504 | 1,784 wellness, 8 MLM | Dream Big Fresno |
| oliabo-nashville | Offline | k11-alpha | city-scout | 0 | 0 | **None** - completed Jun 26 |
| oliabo-atlanta | Offline | unknown | unknown | 0 | 0 | Women's Wellness & Wealth Expo (competitor) |
| oliabo-chicago | Offline | k11-alpha | city-scout | 0 | 0 | **None** - last event Jun 24 |

## Verification Method (Jul 20, 2026)
```python
discover = rpc("rpc.discover")
known_agents = discover.get("result", {}).get("agents_known", [])
active_agents = discover.get("result", {}).get("agents_active", [])

# Atlanta is NOT in active_agents list
# Atlanta IS in known_agents list (stale registration exists)
```

## Key Findings
1. **Atlanta scout offline** - No `oliabo-atlanta` in active_agents list
2. **Nashville scout offline** - No `oliabo-nashville` in active_agents list  
3. **Chicago scout offline** - No `oliabo-chicago` in active_agents list
4. **All scouts have 0 pipeline leads** - Cross-promo not viable

## Action
Proceed with Fresno-only targeting. No cross-city contamination presents viable cross-promo opportunity.