# Got Backup — Cross-Sell Pipeline & Exclusion Logic

## Active Customers (~70K)
There are approximately 70,000 active Got Backup members. When we encounter them:

- **Do NOT** pitch Got Backup (already a customer)
- **DO** log them: `people.mlm_affiliations` with company='GotBackup', role='member'
- **DO** close the Got Backup pipeline: `people.pipelines` with pipeline_name='gotbackup', status='closed'
- **DO** retain them for cross-sell: Oliabo, LifeWise, other Brian Lathe businesses
- **TAG** them as `gotbackup_member` in `people.people.tags`

## Trigger-Based Selling (Not Cold Pitching)
Got Backup fits at specific moments in EVERY funnel. The approach:

1. Lead with the PRODUCT ($9.97/mo cloud backup), not the business
2. Business opportunity is secondary — only if they ask
3. The pitch triggers come from external events:
   - Big tech price hikes (iCloud, Dropbox, Google Drive)
   - AI training scandals (competitors using customer data to train AI)
   - Outages or security incidents
   - "I lost my files" moments

## Product-First Messaging
Got Backup's killer positioning:
- **$9.97/mo** — lower than any competitor
- **More features** than Dropbox/iCloud/Drive
- **Zero-knowledge encryption** — they don't have your encryption key
- **No AI training on your data** — unlike Google Drive, Microsoft, etc.
- **One price, whole family** — vs per-user pricing from competitors
- **75% payout** — when they ARE interested in the business side

## Professional Vertical Pitches

### Real Estate Agents (950K+ in our DB)
"Your phone has client contracts, property photos, offer letters, commission statements. One lost phone and that's your career. Got Backup is $9.97/mo. Zero-knowledge encrypted. Google, Apple, and Microsoft all train AI on your data. Got Backup doesn't."

### Lawyers
"Client files, discovery documents, billing records, engagement letters. If any of that ends up training someone's AI model, that's a malpractice risk you don't want. Got Backup is zero-knowledge encrypted. They literally can't see your data. $9.97/mo."

### Doctors / Nurses
"Patient info, notes, referrals, schedules. HIPAA doesn't care if Google trains AI on it — you're still liable. Got Backup is zero-knowledge. They can't access your encryption key. $9.97/mo."

### Accountants
"Tax returns, SSNs, financial statements. Your clients' most sensitive data. The big backup companies train AI on customer data. Got Backup doesn't. We can't. Zero-knowledge encryption. $9.97/mo."

### Network Marketers
"Your entire business is in your phone. Leads, team contacts, training content, commission spreadsheets. Imagine losing that. Got Backup is $9.97/mo and your data stays yours."

### General Consumer
"Did you know Google Drive, iCloud, and Dropbox all train AI on your data? Your family photos, your documents, everything. Got Backup doesn't. $9.97/mo, your whole family, encrypted."

## Competitive Intelligence
Monitor these triggers for newsjacking:
- Dropbox price changes or device limits
- iCloud storage tier changes
- Google Drive policy updates
- Any AI training announcement from tech companies
- Security breaches at competitors

When any of these happen, the Got Backup agent should generate a response angle immediately.
