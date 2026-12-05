# WordPress.com Church Staff Discovery (Cycle 91, Jul 11 2026)

## Background

After 19 self-hosted church email sources were mined in Chicago, a new source class was discovered: **WordPress.com-hosted church staff pages**. These are subdomains under `wordpress.com` (e.g. `kingdom146590343.wordpress.com`) that churches use as free/cheap hosting. They are NOT discoverable via targeted `site:[churchdomain].org/staff` searches because the domain is `wordpress.com`, not the church's own domain.

## The Discovery Query

The search that found it was intentionally broad:

```
site:wordpress.com "clergy" "Chicago" staff email
```

This returned a hit for `kingdom146590343.wordpress.com/clergy-and-staff/` — an All Saints Church (Glenview/Chicago metro) staff page with 15 real individual emails.

## Why This Works

- WordPress.com-hosted sites use simple HTML with plain `mailto:` links — no JS rendering, no React hydration chunks
- The `site:wordpress.com` operator bypasses the need to know a specific church's domain
- Churches that can't afford a custom domain often use WordPress.com's free tier, which has *better* plain-HTML email visibility than many paid church CMS platforms
- The search returned results even when targeted `site:*.org/staff` searches degraded to Variant B (dictionary pages)

## Search Pattern

```
site:wordpress.com "clergy" "[city]" staff email
```

| Component | Rationale |
|-----------|-----------|
| `site:wordpress.com` | Restricts to WordPress.com subdomain sites (not self-hosted WordPress) |
| `"clergy"` | Catches church staff pages (most use "Clergy and Staff" or similar as title) |
| `"[city]"` | City name helps narrow the otherwise broad search; works for Chicago, may also work for suburbs |
| `staff email` | Signals the page contains individual email addresses |

## Extraction Pattern (Cron-Mode Safe)

The same curl+parse chain from Pitfall #27 works:

```bash
# Step 1: Fetch
curl -sL -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" --max-time 15 \
  "https://{subdomain}.wordpress.com/clergy-and-staff/" -o /tmp/page.html

# Step 2: Extract emails (grep for @domain)
grep -oP '[\w.+-]+@[\w-]+\.[a-z]{2,}' /tmp/page.html | sort -u | grep -viE 'example|your|facebook|twitter|wordpress'
```

## Yield

| Source | Emails | Type |
|--------|--------|------|
| `allsaints_chicago` | 15 (14 allsaintschurch.net + 1 Gmail) | Church staff + parishioner |

Average yield: **10-20 staff emails per source** (higher than self-hosted church sites because WordPress.com hosts multiple congregations with full staff listings).

## Future Search Variants

Try broadened queries when `site:wordpress.com "clergy"` is exhausted:

```
site:wordpress.com "our staff" "church" Chicago
site:wordpress.com "directory" "minister" Chicago
site:wordpress.com "staff" "pastor" "[city]"
```

## Already Known WordPress.com Church Sites (do not re-mine)

None as of Cycle 91 — this was the first WordPress.com-hosted church source discovered.
