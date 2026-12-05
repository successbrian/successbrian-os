# Got Backup Agent Design

**Source:** Brian Lathe — June 12, 2026 session
**Product:** Cloud backup at $9.97/mo
**Comp:** 75% payout on real product (binary plan)
**Coverage:** 190+ countries (banned only in Cuba, Iran, China, North Korea)
**Pitch:** Product-first. Everyone is a customer. Business opportunity is secondary.

## Core Strategic Insights

### The Product Trifecta
1. **$9.97/mo** — no barrier. No one thinks twice about ten bucks.
2. **More features than Dropbox/iCloud/Drive** — you're not asking them to downgrade, you're upgrading them for less.
3. **75% payout on a REAL product** — not snake oil, not inventory. Actual cloud storage people already pay for.

### The Encryption Angle (Strongest Differentiator)
Got Backup uses zero-knowledge encryption — they don't have your encryption key and can't see your data. The big players (Google, Microsoft, Apple) mine your data to train AI. Got Backup's business model is $9.97/mo, not data monetization, so they have no incentive to peek.

For professionals (lawyers, doctors, accountants, real estate agents), this is **non-negotiable**. Storing client files on Google Drive is a malpractice risk they may not even know exists.

**The pitch:** *"You have confidential data. The big guys mine it. We don't. $9.97/mo."*

### The Pre-suasion Pattern
1. Hear it → "Interesting, never thought of that"
2. Mull it over → "My contact list, my leads, my financials..."
3. Panic → "ALL my client files are in Google Drive. ALL my business docs are in OneDrive."
4. Close → $9.97/mo becomes the cheapest insurance they'll ever buy.

The agent's job is to plant the seed early and be there when the panic hits.

### Low Ticket = Tribe Building
$9.97 gets them in the door. Monthly relationship. They don't forget you. Now they're in the tribe — open to Oliabo ($110/mo), LifeWise, whatever's next. The $9.97 isn't the money, it's the **membership fee to the tribe**.

### Newsjack the Giants
When Dropbox, iCloud, or Google Drive:
- Raise prices
- Change terms of service
- Get caught using customer data for AI training
- Have outages or security incidents

Blog about it within 24 hours. Their mistakes are your advertising.

| They Do This | You Say |
|-------------|--------|
| Raise prices | "iCloud raised prices. Got Backup hasn't. $9.97/mo forever." |
| AI training scandal | "Google trains AI on your Drive files. Got Backup can't. Zero-knowledge encryption." |
| Outage | "Google Drive was down yesterday. Got Backup wasn't." |
| Device limit changes | "Dropbox limits free users. Got Backup doesn't." |

## Target Verticals (Priority Order)

| Priority | Vertical | Why | Pitch Angle |
|----------|----------|-----|-------------|
| **1** | **Real Estate Agents** | 950K+ in DB. Mobile, client files, contracts, photos. One lost phone = disaster. | Client data + AI training risk |
| **2** | **Nurses** | Trusted, cash-strapped, looking for side income. Natural networkers. | Side income + security |
| **3** | **Teachers** | Same — trusted, underpaid, natural connectors who teach for a living. | Same |
| **4** | **Pastors** | Community leaders, trust-based, understand serving others. | Same |
| **5** | **Professionals** | Lawyers, doctors, accountants, CPAs with confidential data. | Malpractice risk |
| **6** | **Network Marketers** | Already in the ecosystem. Leads, content, team data. | Upgrade from free tools |
| **7** | **General Consumers** | Family photos, documents, "did you know they train AI on your stuff?" | Privacy awakening |

### Why Real Estate Agents First
- 950K+ already loaded in people_unified from license rosters (CA DRE, FL DBPR, etc.)
- They are **already entrepreneurial** — adjacent to network marketing
- They have **client files, contracts, photos** — one lost phone = career disaster
- They work **mobile** — phones, laptops, tablets all need backup
- They understand **relationships and referrals** — natural networkers
- Brian already has **vibe-coded website ideas** for RE agents

### Nurses, Teachers, Pastors as Networkers
All three are **teachers in their hearts**. Network marketing is really about **teaching and leading**, not selling. These professions already:
- Break down complex ideas and guide people (teachers)
- Educate patients and families (nurses)
- Lead congregations and teach principles (pastors)
- Walk people through major life decisions (all three)

They're already doing network marketing — they just haven't signed up for it yet. Got Backup is just the curriculum.

## Competitive Intelligence Watch

Monitor for newsjacking opportunities:
- **Dropbox** — price changes, free tier limits, device restrictions, AI training announcements
- **iCloud** — storage price hikes, per-user pricing changes, security incidents
- **Google Drive** — AI training on user data, outages, Workspace price changes, policy updates
- **OneDrive** — Microsoft 365 bundling changes, enterprise pricing
- **Backblaze** — any competitive moves

Each change is a blog post opportunity and a pitch angle.

## Funnel Integration

Got Backup has a spot in every funnel Brian builds. When someone hits a milestone in LifeWise/Oliabo/etc. — that's the trigger to introduce Got Backup.

The flow: Low ticket ($9.97) → tribe membership → trust → upsell to Oliabo ($110/mo), LifeWise, etc.

## Initial Agent Run (scheduled 7am Sat June 13)

First run is research-only. The agent should:
1. Query people_unified for real estate agents by source/license type
2. Find 100 candidates with names and why they're a good fit
3. Research recent competitive moves (Dropbox price hikes, AI scandals)
4. NOT contact anyone — Brian reviews first

## Data Sources in the Ecosystem

- `people_unified.people` — 1.77M people across professions
- `leads_db.public.leads` — 89K tagged leads
- `lead_scraper.oliabo_leads` — 1.34M pipeline leads
- Lead sources already tagged "GotBackup-ready": 2,563 (from May 2026 analysis)
- Existing `oliabo_gotbackup` database with outreach queue

## Existing Member Exclusion

If the agent encounters someone already in Got Backup:
- Do NOT pitch Got Backup to them
- Tag them as `gotbackup_member` in people_unified
- Close the Got Backup pipeline (status='closed')
- Keep them active for cross-selling Oliabo, LifeWise, etc.

See `prospecting/existing-member-exclusion` skill for the full procedure.
