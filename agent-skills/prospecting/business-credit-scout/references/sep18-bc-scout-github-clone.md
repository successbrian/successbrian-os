# Sep 18, 2026 — GitHub Direct Clone Approach (BC Scout)

> **When HN founder GitHub matching fails (0/32 on Sep 18), clone SMB vertical repos directly and extract ALL commit emails.**

## Context

HN Show HN founder GitHub username matching (`search/commits?q=author:USERNAME`) returned **0/32 matches** on Sep 18, 2026. The assumption that HN founders use the same username on GitHub has broken down. Pivoted to direct repository cloning of SMB-focused repos.

## Method

1. Identify SMB vertical repos (invoicing, CRM, ERP, POS, HR, Fleet, inventory)
2. `git clone --quiet --depth 50 https://github.com/{owner}/{repo}.git /tmp/bc_repo_{owner}__{repo}`
3. `git -C /tmp/bc_repo_... log --all --no-merges --format='%an|%ae'`
4. Filter by quality (valid email, real name, skip noreply/role/corporate)
5. Check DB dedup (email-based via `people.emails`)
6. Insert via `psql -f file.sql` (cron-safe for arrays/parentheses)

## Sep 18 Results

- **10 repos cloned**: InvoiceShelf, crater, open-mercato, DoliCloud, ModernWMS, frappe_erpnext, odoo, condo, project-camp, woocommerce
- **50 valid candidates** extracted (after dedup within repos)
- **28 net-new** after DB dedup (22 already in DB)
- **10 selected and inserted**: Bernard Esch, Miguel Gasca, Ahmed Azzabi, Maksymilian Gala, Jack Tomaszewski, Patryk Bojczuk, Kamil Wrobel, Szymon Sapiecha, Piotr Karwatka, Dmitry Koviazin
- **IDs**: 290699114-290699123

## Why This Works

SMB vertical repos naturally attract business owners as contributors. Invoicing/CRM/ERP repos specifically attract people who manage business finances — prime business credit prospects.

## Selection Criteria (Sep 18)

From 28 net-new candidates, selected top 10 by:
1. Real full name (both first AND last, 2+ chars each)
2. Valid email domain (not .local, .lan, noreply, .github.io)
3. Personal domain bonus (+3): gmail, outlook, proton, hey, pm.me, icloud
4. Company domain bonus (+2): any legitimate business domain
5. Name/email correlation (+1): email local part contains surname parts
6. Minimum score threshold: 3+

Notable rejects: @users.noreply.github.com, @.local domains, GitHub ID-only names, parenthetical names like "Thomas (thc)", company names as surnames (Szymon SOFTIQ -> corrected to Szymon Sapiecha from email).
