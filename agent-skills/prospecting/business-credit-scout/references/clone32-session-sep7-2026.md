# Clone32 Session — Sep 7, 2026

## Summary
- Ran `scout_credit_clone32.py` — 59 repos cloned, 0 prospects inserted
- Ran `discover_clone32.py` — found 200+ fresh repos in untapped verticals

## Root Cause: Name Parsing Failure

**Problem:** Git display names are handles (e.g., `alphaLocks`, `israelvaday`) and email local parts have numeric suffixes (e.g., `israelvaday97@gmail.com`). The `parse_email_local()` function splits on `[._-]` and requires both parts to be alphabetic, but `israelvaday97` contains digits.

**Example from `israelvaday/bhgaragedoormetrodetroit.com`:**
```
alphaLocks <oren.siyonov@gmail.com>        → Already in DB (from clone31)
israelvaday <israelvaday97@gmail.com>      → FAILS: parse_email_local returns (None, None)
```

**Current `parse_email_local()` logic:**
```python
parts = [p for p in re.split(r'[._\-]+', local) if p and len(p) >= 2 and p.isalpha()]
```
This rejects `israelvaday97` because `isalpha()` is False.

## Fix Needed
Strip trailing digits from the local part before splitting:
```python
local = re.sub(r'\d+$', '', local)  # Remove trailing digits
parts = [p for p in re.split(r'[._\-]+', local) if p and len(p) >= 2 and p.isalpha()]
```

This would convert `israelvaday97` → `israelvaday` → still fails (single token).

Better approach: When email local is a single token with trailing digits, treat it as a first name and try to get surname from GitHub profile name or repo owner.

## Discover Results (Fresh Verticals for Clone33)

### High-Yield Verticals (20+ repos each after student guards)
| Vertical | Repos | Notes |
|----------|-------|-------|
| garage door installation | 20 | Many real business sites |
| furniture repair restoration | 20 | Mix of real + student |
| appliance repair business | 20 | Many wilsonramstead repos (likely agency) |
| computer repair business | 20 | Real marketing sites |
| electronics retail store | 20 | Many student/class projects |
| home automation installation | 20 | Mostly HA configs, few business |
| security system installation | 20 | Mix |
| smart home installation | 20 | Mostly enthusiast |
| pc components store | 20 | Many student projects |

### Medium-Yield Verticals (5-15 repos)
- garage door repair business (6)
- overhead door company (6)
- watch repair business (7)
- jewelry repair service (4)
- mobile rv repair (15)
- mobile trailer repair (3)
- boat repair service (5)
- shoe repair business (10)
- leather goods repair (6)
- bicycle repair shop (20 - but ALL appear to be same class project `webtech-wheelhouse`)

### Low-Yield / Contaminated
- custom furniture repair (20 - mostly student `Nysaabhi/2xx` series)
- disc jockey services (2 - irrelevant)
- computer store business (5 - mostly old/simulators)

## Recommended Clone33 Repo List
Focus on solo-dev repos in these verticals (avoid wilsonramstead agency network):
- Garage door: `israelvaday/bhgaragedoormetrodetroit.com`, `mickey-garage-door/website`, `erikolvera/jms-the-garage-door-men`
- Furniture: `HTMLStaticWorks/Furniture_Repair_Restoration_Service`, `srinivaska2103/Furniture-Repair-Restoration-Service`
- Appliance: `TesterBaku/appliance-repair-website`, `wilsonramstead/the-appliance-guy` (check if agency)
- Computer repair: `mzdad/bytecare-homepage`, `investorsmithicthub0-spec/computer-repair-website`, `muhammedRinshad210/abc-computer-care-seo`
- Watch repair: `mph90/watchcraft`, `hadleynet/watch_repair`
- Mobile RV: `aprilb863/american-mobile-rv-website`, `spencerbrunnertmain/asap-rv-repair`, `remedyrvworks-art/REMEDYRVWORKS.GITHUB.IO`
- Shoe repair: `svaeinki/Napoli` (Electron app for shoe repair shop)

## Key Metrics
- Current credit-scout count: 9,211
- Clone32: 59 repos → ~40 unique committers → 0 inserts (name parsing)
- Discover32: 200+ candidate repos after student guards
- Target for clone33: 10 clean prospects