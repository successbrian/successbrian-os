# Simple Single-File Dashboard Pattern

When the full PWA (service worker, manifest, cache, CSP) causes issues, use this single-file approach.

## Why Single-File Works Better Here

- **No service worker cache** - eliminates stale app.js problems
- **No manifest/CSP issues** - inline scripts work fine
- **No build step** - edit HTML, deploy instantly
- **Works everywhere** - any static host (here.now, GitHub Pages, Netlify, etc.)
- **Debuggable** - F12 console shows exact errors

## Template Structure

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Dashboard</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <!-- Inline tailwind config -->
  <script>tailwind.config = { theme: { extend: { colors: { teal: { 400: '#00d4aa' } } } } }</script>
  <style>
    /* Minimal custom CSS */
    .card { background: #0f172a; border: 1px solid #1e293b; border-radius: 1rem; padding: 1rem; }
    .stat-value { font-size: 2rem; font-weight: 700; color: #00d4aa; }
    .error-banner { position: fixed; top: 0; left: 0; right: 0; background: #ef4444; color: white; padding: 0.5rem; text-align: center; z-index: 100; display: none; cursor: pointer; }
  </style>
</head>
<body class="bg-slate-950 text-white min-h-screen">
  <!-- Error banner at top - tap to retry -->
  <div id="error-banner" class="error-banner" onclick="location.reload()">API Error - Tap to Retry</div>

  <main class="p-4 pb-24 max-w-4xl mx-auto">
    <!-- Summary cards with real data -->
    <div class="grid grid-cols-2 gap-3 mb-6" id="summary-cards">
      <div class="card">
        <div class="stat-label">Enriched Today</div>
        <div class="stat-value" id="enriched-count">—</div>
        <div class="text-xs text-slate-500 mt-1">Target: 100/day</div>
        <div class="h-4 bg-slate-800 rounded-full mt-2 overflow-hidden">
          <div id="enriched-bar" class="bar bg-gradient-to-r from-teal-400 to-teal-600" style="width: 0%"></div>
        </div>
        <div class="text-xs text-slate-500 mt-1" id="enriched-percent">0%</div>
      </div>
      <!-- ... more cards -->
    </div>

    <!-- Charts -->
    <div class="card mb-6">
      <h3 class="font-semibold mb-4">MSV Enrichments (7 Days)</h3>
      <div class="h-40 flex items-end justify-around gap-1 px-2" id="msv-chart"></div>
    </div>
    <!-- ... more sections -->
  </main>

  <script>
    const API = 'https://your-api-url/api/v1';
    const errorBanner = document.getElementById('error-banner');

    function showError(msg) {
      errorBanner.textContent = msg + ' - Tap to Retry';
      errorBanner.style.display = 'block';
    }

    function hideError() { errorBanner.style.display = 'none'; }

    async function fetchJSON(url) {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    }

    async function loadAll() {
      try {
        hideError();
        const summary = await fetchJSON(API + '/summary');
        // ... render all sections
      } catch (e) {
        console.error('Load failed:', e);
        showError('Failed to load: ' + e.message);
      }
    }

    // Bar chart renderer
    function renderBarChart(containerId, data, valueKey, colorFn, showValue) {
      const container = document.getElementById(containerId);
      if (!container || !data.length) return;
      const maxVal = Math.max(...data.map(d => d[valueKey]), 1);
      container.innerHTML = data.map(d => {
        const val = d[valueKey] || 0;
        const height = Math.max((val / maxVal) * 100, 2);
        const color = typeof colorFn === 'function' ? colorFn(d) : colorFn;
        return `<div class="chart-bar"><div class="w-full bar" style="height: ${height}%; background: ${color}"></div></div>`;
      }).join('');
    }

    // Auto-refresh + pull-to-refresh
    loadAll();
    setInterval(loadAll, 30000);
    let startY = 0;
    document.addEventListener('touchstart', e => { if (window.scrollY === 0) startY = e.touches[0].clientY; }, {passive: true});
    document.addEventListener('touchmove', e => { if (startY && e.touches[0].clientY - startY > 100) { startY = 0; loadAll(); } }, {passive: true});
  </script>
</body>
</html>
```

## Key Patterns

| Pattern | Implementation |
|---------|----------------|
| Error handling | Red banner at top, tap to `location.reload()` |
| Loading states | Show `—` initially, replace with real data |
| Chart rendering | Flex-based bars, height = % of max value |
| Auto-refresh | `setInterval(loadAll, 30000)` + visibility check |
| Pull-to-refresh | Touch events, >100px drag triggers reload |
| Cache-busting | Not needed - single file, no SW |

## Deployment

```bash
# Publish to here.now
~/.agents/skills/here-now/scripts/publish.sh /path/to/folder

# Or any static host - just drop index.html
```

## When to Use This vs Full PWA

| Use Simple Single-File | Use Full PWA |
|------------------------|--------------|
| Quick iteration, debugging | Production, installable app |
| Cache/CSP issues | Offline-first required |
| Need instant deploy | Push notifications needed |
| Team without build tools | Background sync needed |

## Verification

After deploy, test:
1. Open URL, hard refresh (`Ctrl+Shift+R`)
2. Data should populate within 1-2 seconds
3. Red banner appears if API down - tap to retry
4. Pull down on mobile refreshes
5. Auto-refresh every 30s