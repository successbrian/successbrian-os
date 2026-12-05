# here.now Deployment Pattern

## Overview

here.now is a static site hosting service for agents. Provides permanent HTTPS URLs, custom domains, workspaces, and private drives.

## Installation

```bash
# Via skills (preferred)
npx skills add heredotnow/skill --skill here-now -g

# Or direct install
curl -fsSL https://here.now/install.sh | bash
```

## Authentication (Agent Sign-In Flow)

```bash
# 1. Request code sent to email
curl -sS https://here.now/api/auth/agent/request-code \
  -H "content-type: application/json" \
  -d '{"email": "your-email@example.com"}'

# 2. Check email for 6-digit code (format: XXXX-XXXX)
# 3. Verify code
curl -sS https://here.now/api/auth/agent/verify-code \
  -H "content-type: application/json" \
  -d '{"email": "your-email@example.com", "code": "XXXX-XXXX"}'

# 4. Save API key (returned as 'apiKey')
mkdir -p ~/.herenow
echo "YOUR_API_KEY" > ~/.herenow/credentials
chmod 600 ~/.herenow/credentials
```

## Publishing Sites

```bash
# Basic publish
~/.agents/skills/here-now/scripts/publish.sh /path/to/folder
# → Creates new site, returns URL like https://adjective-noun-xxxx.here.now/

# Update existing site
~/.agents/skills/here-now/scripts/publish.sh /path/to/folder --slug existing-slug
# → Updates same URL

# Publish to workspace (team)
~/.agents/skills/here-now/scripts/publish.sh /path --workspace myteam
# → https://adjective-noun-xxxx.myteam.here.now/

# Custom domain
~/.agents/skills/here-now/scripts/publish.sh /path --domain dashboard.example.com
```

## Features

| Feature | Description |
|---------|-------------|
| Static hosting | HTML, CSS, JS, images, PDFs, videos |
| Directory listing | Auto-generated with image gallery |
| Single file view | Auto-viewer for images, PDFs, videos |
| Access control | Public, password, invite-only |
| Workspaces | Team accounts at `{label}.{workspace}.here.now` |
| Custom domains | Your own domain via CNAME |
| SPA routing | `--spa` flag serves index.html for unknown paths |
| Drives | Private file storage with scoped tokens |
| Site Data | Lightweight KV store per site |
| Analytics | View counts, referrers, geo |
| Version history | Previews, rollback |
| Proxy routes | Forward paths to other services |

## PWA Deployment

```bash
# Build PWA folder with:
# - index.html
# - manifest.json
# - sw.js (service worker)
# - icons/ (72-512px)
# - app.js

~/.agents/skills/here-now/scripts/publish.sh /path/to/pwa
```

## Important: Cache Busting

here.now caches files. Always use cache-busting for JS/CSS:
```html
<script src="/app.js?v=202608220930"></script>
```

Update the version on each deploy to force fresh fetch.

## Verification

```bash
# Check site is live
curl -sf https://your-slug.here.now/ | head -5

# Check specific file
curl -sf https://your-slug.here.now/app.js?v=202608220930 | head -5
```

## Pitfalls

| Issue | Fix |
|-------|-----|
| Old JS cached | Add `?v=TIMESTAMP` to script src |
| CORS errors | API must set `access-control-allow-origin` |
| SPA routing broken | Use `--spa` flag when publishing |
| Auth expired | Re-run agent sign-in flow |
| File size limit | Files > 50MB need Drives |

## Our Deployment

- **Dashboard API**: `https://bone-how-delays-mountains.trycloudflare.com/api/v1`
- **PWA (complex)**: `https://azure-cobble-c2zj.here.now/`
- **Simple dashboard**: `https://marine-willow-2x63.here.now/`
- **Auth**: `aiprofits.2025@gmail.com` with API key in `~/.herenow/credentials`