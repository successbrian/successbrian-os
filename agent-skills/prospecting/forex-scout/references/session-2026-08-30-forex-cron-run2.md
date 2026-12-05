# Forex Scout — Aug 30, 2026 Cron Run (Run 2)

**Result:** 55 net-new prospects after junk cleanup (64 raw → 55 clean). DB: 786 → 841 people.

## Run configuration

- **Script:** `scripts/forex_scout_v3.py` (patched in-place: rm -rf removed, .internal filter added)
- **Windows:** SEP-2024, OCT-2024, NOV-2024 (all previously untapped), TODAY
- **Terms:** 14 (forex, mt5, xauusd, mql5, metatrader, scalper, xau, forex-trading, trading-bot, expert-advisor, price-action, gold-trading, prop-firm, eurusd)
- **GITHUB_TOKEN:** not set (60 core req/hr unauthenticated)

## Cron-mode fixes applied to script

1. **rm -rf removed** — the tirith security scanner blocks rm -rf in cron mode. Both pre-clone and post-clone rm -rf calls removed. Replaced with timestamped CLONE_DIR so each run starts fresh.
2. **.internal domain filter added** — ec2-user@ip-172-31-...compute.internal AWS default emails slipped through. Added r'\.internal$' to JUNK_EMAIL_PATTERNS. The existing @.*\.local pattern did NOT catch .internal.
3. **root@localhost filter added** — not caught by @.*\.local (localhost has no dot). Added explicit pattern.
4. **WINDOWS advanced** — SEP/OCT/NOV-2024 all mined. Next untapped: JUL-2024, AUG-2024.

## Post-run cleanup (4 junk records removed)

| ID | Name | Email | Reason |
|----|------|-------|--------|
| 278363635 | Ec User | ec2-user@ip-172-31-26-1...compute.internal | AWS EC2 default, not a person |
| 278363635 | Ec User | ec2-user@ip-172-31-18-96...compute.internal | AWS EC2 default, not a person |
| 278363425 | Elon Musk | elon.musk@spacex.com | Fake/joke commit |
| 278363489 | Developer Forextainment | developer.forextainment@gmail.com | Brand name, not a person |

Plus root@localhost email removed from ID 278363424 ("Ukw Tur").

**FK-safe delete order:** tasks (3 rows) → emails (5 rows) → people (3 rows), in one transaction.

## Sources status (confirmed)

- Reddit r/Forex: 403 Blocked (Cloudflare anti-bot)
- Twitter/X: Login wall (HTTP 200 but content inaccessible)
- YouTube: HTML rendered via JS, 0 emails in static curl (structure changed Aug 28)
- GitHub: Working (search + clone + git log pipeline)
