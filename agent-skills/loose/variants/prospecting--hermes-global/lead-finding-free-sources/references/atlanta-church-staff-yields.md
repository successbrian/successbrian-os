# Atlanta Church Staff Directory Yields (Jul 12, 2026)

## Summary
Most Atlanta church staff pages are JS-rendered and yield zero emails from curl. However, **Squarespace list-item pattern** sites (Peachtree Christian Church) yield clean HTML with names, roles, and emails. Test Squarespace detection first.

## Tested Sites

| Church | URL | Yield | Reason |
|--------|-----|-------|--------|
| **Peachtree Christian Church** | peachtree.org/ministers-and-staff | ✅ **6 emails** | Squarespace list-item pattern (clean HTML) |
| Buckhead Church | buckheadchurch.org/directory | ❌ 0 | Next.js, JS-rendered |
| First Presbyterian Atlanta | firstpresatlanta.org | ❌ 0 | JS-rendered |
| Dunwoody United Methodist | dunwoodyumc.org | ❌ 0 | JS-rendered, only generic mailto |
| Johnson Ferry Baptist | jfbc.org | ❌ 0 | JS-rendered |
| New Covenant Baptist Atlanta | newcovenantatlanta.com | ❌ 0 | Wix platform, JS-rendered |
| Mt. Vernon Presbyterian | mtvernon.org | ❌ 0 | JS-rendered |
| Johns Creek Church | johnscreekchurch.org | ❌ 0 | JS-rendered |
| North Avenue Presbyterian | napc.org | ❌ 0 | JS-rendered |
| Grace Midtown | gracemidtown.org | ❌ 0 | JS-rendered |
| Passion City Church | passioncitychurch.com | ❌ 0 | JS-rendered |
| Big Star Church | bigstar.org | ❌ 0 | JS-rendered |
| Intimacy With God Atlanta | intimacywithgodatlanta.org | ❌ 0 | JS-rendered |

## Detection Pattern
Before spending time on a church staff page, check if it's Squarespace:

```bash
curl -s -L -A "Mozilla/5.0" "https://church.org/staff" | grep -c 'squarespace'
# If 0, likely JS-rendered or non-Squarespace → low probability
# If >0, check for list-item pattern:
curl -s -L -A "Mozilla/5.0" "https://church.org/staff" | grep -c 'list-item-content__title'
# If >0, clean extraction possible
```

## Extraction Pattern Used
The `<h2 class="list-item-content__title">` + `mailto:` within same `<li>` block pattern (see SKILL.md → Squarespace List-Item Staff Pages section).

## Peachtree Christian Church Results
6 staff with names, roles, and real emails:
- Robin Schulz — rschulz@peachtree.org — Children's Ministry Director
- Sylvie Lansdowne — slansdowne@peachtree.org — Exec Assistant/Wedding Coordinator
- Julia Hill — jhill@peachtree.org — Facilities Director
- Leslie Highsmith — lhighsmith@peachtree.org — Church Accountant
- Jeff Harbin — jharbin@peachtree.org — Music Director
- Ella Higgins — ehiggins@peachtree.org — Youth Director/Arts Academy Director

## Recommendation for Atlanta
- Pre-filter for Squarespace before attempting extraction
- ~1 in 13 Atlanta churches tested yielded staff data (7.7%)
- Focus on smaller/independent churches — large megachurches are uniformly JS-rendered
- Check `Squarespace` in the HTML source or URLs containing `squarespace-cdn.com`
