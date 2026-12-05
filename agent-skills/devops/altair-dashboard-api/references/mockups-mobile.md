# Mobile Dashboard Mockups

## Published URLs

- **Mobile mockups (5 screens):** https://flint-vision-xcnf.here.now/
- **API docs:** https://zephyr-epoch-5k5v.here.now/

## Source

`/tmp/dashboard-mockups/mobile.html`

## Screens

| Screen | Description |
|--------|-------------|
| **Home** | Stats row (enriched, SearXNG, CEO, triage) • Goal % animated bar • Quick actions (Approve/Deny/Dig Deeper/Ignore) • 30-day enrichment bar chart |
| **Approvals** | Empty state (0 pending) • Ready for YES/NO cards |
| **Leads** | Filter tabs (Enriched/SearXNG/Pending/New) • Lead table with name, source, email, score |
| **Intel** | Triage cards with Dig Deeper/Ignore • Priority badges (Critical/Important/Resolved) • Lyra alerts |
| **Settings** | API connections • here.now account • Display toggles • Sign out |

## Navigation

Fixed bottom tab bar (Home/Approvals/Leads/Intel/Settings) — native app feel.

## Tech Stack

- **HTML/CSS/JS** (Tailwind CSS via CDN)
- **Vanilla JS** for tab switching, filter buttons, lead row clicks
- **CSS Grid/Flexbox** for responsive layout
- **Tailwind dark theme** with teal accent (`#00d4aa`)

## Publishing

```bash
# Initial publish
~/.agents/skills/here-now/scripts/publish.sh /tmp/dashboard-mockups
# → https://flint-vision-xcnf.here.now/

# Update
~/.agents/skills/here-now/scripts/publish.sh /tmp/dashboard-mockups --slug flint-vision-xcnf

# Team workspace
~/.agents/skills/here-now/scripts/publish.sh /tmp/dashboard-mockups --workspace altair-team
```

## Next Steps

1. **Connect live API** — Replace mock data with `fetch()` calls to `https://bone-how-delays-mountains.trycloudflare.com/api/v1/*`
2. **Add WebSocket** — Listen for `approval_new`, `triage_decided`, `enrichment_update` events
3. **Add Chart.js** — Replace CSS bar chart with interactive Chart.js
4. **PWA manifest** — Add `manifest.json` for installable PWA
4. **Capacitor wrapper** — Build Android APK from web app
5. **Push notifications** — Web Push API for approval/intel alerts