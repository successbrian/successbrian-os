# Atlanta Church Staff Directory Hits (Jul 11, 2026)

## Successful Hit: St. James United Methodist Church (Buckhead)

**URL:** `https://stjamesatlanta.org/staff/`
**CMS:** WordPress + Elementor
**Email format:** `firstinitiallastname@stjamesatlanta.org`

### Extraction Steps

1. **Get staff names from HTML headings:**
```bash
curl -sL --max-time 15 -A "Mozilla/5.0 ..." "https://stjamesatlanta.org/staff/" | \
  grep -oP '<h2[^>]*>.*?</h2>' | grep -oP '>[^<]+<'
```

2. **Get staff emails from mailto links:**
```bash
curl -sL --max-time 15 -A "Mozilla/5.0 ..." "https://stjamesatlanta.org/staff/" | \
  grep -oP '[\w.+-]+@[\w-]+\.[\w.-]+' | sort -u
```

3. **Get roles** from nearby `<div class="elementor-heading-title">` elements following each name.

### Staff Names Emails Roles Found

| Name | Email | Role |
|------|-------|------|
| Rev. Susan Landry | susan.gary.landry@ngumc.net | Senior Pastor |
| Rev. Matthew Cason | mcason@stjamesatlanta.org | Associate Pastor |
| Andrew Schmidt | aschmidt@stjamesatlanta.org | Director of Music Ministries |
| Marcela Meeks | mmeeks@stjamesatlanta.org | Director of Children's Arts & Ministry |
| Victoria Cason | vcason@stjamesatlanta.org | Director of Youth Ministry |
| Steve Hicks | shicks@stjamesatlanta.org | Building & Grounds Director |
| Shannan Wassel | swassel@stjamesatlanta.org | Finance & Membership Manager |
| Kitty Turner | kturner@stjamesatlanta.org | Communications & Office Manager |
| Cody Ellis | cellis@stjamesatlanta.org | Director of Activities |
| Lee Padhye | lpadhye@stjamesatlanta.org | Administrative Assistant |
| Susan Viers | sviers@stjamesatlanta.org | Preschool Director |

### Insertion Rule Applied

Per the MAX 3 rule, only 3 were inserted:
- Susan Landry (Senior Pastor — community leader)
- Matthew Cason (Associate Pastor)
- Kitty Turner (Communications Manager — handles event communications)

## Misses: Atlanta Churches with Zero Leads Yield

| Church | URL | Reason |
|--------|-----|--------|
| Perimeter Church | perimeter.org/staff/ | 403 Forbidden (Cloudflare WAF) |
| Johnson Ferry Baptist | johnsonferry.org/leadership/ | Cloudflare email protection — only role-based email (info@jfbc.org) |
| Trinity Presbyterian | trinityatlanta.org/discover-trinity/staff | WordPress page with no plain-text emails |
| St. John Atlanta | stjohnatlanta.org/about-us/staff | All role-based emails (office@, children@, musicminister@) |
| Oak Grove UMC | ogumc.org/about/staff/ | No emails in plain HTML |
