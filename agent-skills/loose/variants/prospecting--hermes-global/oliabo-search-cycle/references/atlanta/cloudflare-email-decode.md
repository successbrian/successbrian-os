# Cloudflare Email Protection Decoding

Many church/org staff pages use Cloudflare Email Protection to hide email addresses from scrapers. The email appears as:

```html
<a href="/cdn-cgi/l/email-protection#092c3b3960676f6649636f6b6a27667b6e">[email protected]</a>
```

The `#`-prefixed hex string after `email-protection` is XOR-encoded with the first two hex digits serving as the XOR key.

## Extraction Pattern

```bash
# Find the hash in HTML
grep -oP 'email-protection#[a-f0-9]+' page.html
```

## XOR Decode

```python
def decode_cloudflare_email(hash_hex):
    """
    Decode a Cloudflare email protection hash.
    hash_hex: the hex string after '#' (e.g. '092c3b3960676f6649636f6b6a27667b6e')
    Returns: decoded email string
    """
    key = int(hash_hex[:2], 16)
    result = ''
    for i in range(2, len(hash_hex), 2):
        result += chr(int(hash_hex[i:i+2], 16) ^ key)
    return result.strip()
```

### One-liner (bash + python3)

```bash
python3 -c "
s = '092c3b3960676f6649636f6b6a27667b6e'
key = int(s[:2], 16)
print(''.join(chr(int(s[i:i+2],16)^key) for i in range(2,len(s),2)))
"
```

## Real Example (Jul 11, 2026)

**Johnson Ferry Baptist Church** (Marietta, GA) — `https://www.johnsonferry.org/leadership/`

- Found in HTML: `email-protection#092c3b3960676f6649636f6b6a27667b6e`
- Decoded: `%20info@jfbc.org`
- Result: `info@jfbc.org` (role-based — skip)

## Pitfalls

1. **Role-based addresses are common** — Many decoded emails are info@, office@, contact@. Do NOT insert role-based leads. Max 3 real people per organization.
2. **Leading whitespace/URL encoding** — `%20` may prefix the decoded email. Strip it.
3. **Multiple protection hashes on one page** — Each email address has its own hash. Scan all of them.
4. **Not all churches use Cloudflare** — Perimeter Church (Atlanta) returns 403 with Cloudflare WAF. Detect by HTML containing `/cdn-cgi/l/email-protection`.
5. **No email in the source** — Some Cloudflare-protected pages also serve email addresses through JavaScript, not just the mailto link. Check the JS-rendered DOM as fallback.

## Atlanta Metro Churches Tested (Jul 11, 2026)

| Church | URL | Status | Yield |
|--------|-----|--------|-------|
| St. James UMC (Buckhead) | stjamesatlanta.org/staff/ | ✅ Open | 11 staff names + 12 emails (3 role-based skip) |
| Johnson Ferry Baptist (Marietta) | johnsonferry.org/leadership/ | ✅ Open, CFXOR | 1 role-based email (info@) |
| Perimeter Church | perimeter.org/staff/ | ❌ 403 | 0 |
| Trinity Presbyterian | trinityatlanta.org/discover-trinity/staff | ❌ No email found | 0 |
| St. John Atlanta | stjohnatlanta.org/about-us/staff | ✅ Open | 6 emails (all role-based) |
