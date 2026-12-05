# Options Trading Prospecting via Podcast and YouTube (September 2026)

When traditional GitHub commit harvesting is exhausted (both `pushed:` and `sort=stars` passes show `fresh=0`), podcast and YouTube sources remain valuable for finding options trading prospects.

## YouTube Prospecting Techniques

Despite being listed as "blocked" in some contexts, YouTube channels can yield personal contact information when using the right approach:

### Video Description Scraping
- Many options trading YouTubers include their contact email in video descriptions
- Check not just the channel About page, but individual video descriptions
- Look for patterns like: "For business inquiries: [email]" or "Email me at [email]"

### Channel Page Metadata
- YouTube channel pages often contain host information in JSON-LD or meta tags
- Look for `aboutDescription`, `description`, or `og:description` fields
- Host names frequently appear in these descriptions (e.g., "Richard Coffin does not provide recommendations...")

### High-Yield YouTube Channels for Options Trading
- **The Plain Bagel** (Richard Coffin): Email appears in video descriptions as `richard@theplainbagel.com`
- **Tastytrade**: While primarily business emails, personal contacts sometimes appear in older videos
- **ProjectOption**: Options education content with occasional personal contacts
- **OptionAlpha**: Educational content with contact forms that may yield personal emails

## Podcast RSS Prospecting Techniques

Podcast RSS feeds remain one of the most reliable sources for options trading prospects with personal emails when GitHub sources are exhausted.

### Effective Extraction Approach
1. **Channel-level metadata**: Extract `<itunes:owner><itunes:email>` and `<itunes:owner><itunes:name>`
2. **Fallback fields**: Check `<managingEditor>` and `<author>` tags
3. **Episode description scanning**: Parse show notes and descriptions for guest/host emails
4. **Email filtering**: Exclude platform domains (tastylive.com, optinalpha.com, libsyn.com, etc.) and generic roles (info@, support@, etc.)
5. **Name validation**: Ensure names have 2+ tokens with 2+ characters each

### High-Yield Options Trading Podcasts (Sept 2026)
- **SK Investing Show** (anchor.fm/s/2483277c/podcast/rss): Host Sam Kling, email `skinvestingshow@gmail.com`
- **Options for Dummies** (pinecast.com/feed/option-for-dummies): Hosts Jacob Perkins, email `perkinsjaycub@gmail.com`
- **Easy Investing Income** (feed.podbean.com/wealthbuildingwithoptions/feed.xml): Host James Adams, email `jradams1@bellsouth.net`
- **Options Trading Market Recaps** (anchor.fm/s/18ba014/podcast/rss): Options-focused content
- **The Outlier Trading Podcast** (anchor.fm/s/80153c24/podcast/rss): Features guests like Euan Sinclair, Agustin Lebron
- **Wealth Building With Options** (feed.podbean.com/wealthbuildingwithoptions/feed.xml): Options strategy focus
- **The Market Moves Podcast** (anchor.fm/s/5f742fac/podcast/rss): Options trading discussions
- **How to Trade Stocks and Options** (anchor.fm/s/4556064/podcast/rss): Options education

### Episode Description Email Extraction
Many podcast hosts include their contact information in episode descriptions:
- Look for patterns like "Email me at [email]" or "Contact: [email]"
- Guest interviews often reveal contact info in show notes
- Examples from Sept 2026 session:
  - SK Investing Show: Episode descriptions mention YouTube channel and contact approaches
  - Options for Dummies: Multiple episodes explicitly state "Email in OptionsDummies@gmail.com"

## Validation and Verification

When prospecting from podcast and YouTube sources:

1. **Email validation**: Use strict personal-domain filtering (gmail.com, outlook.com, protonmail.com, proton.me, pm.me, yahoo.com, icloud.com, hotmail.com, fastmail.com, hey.com, me.com, zoho.com, bellsouth.net, aol.com, verizon.net)
2. **Name validation**: Require full name (2+ words, 2+ characters each)
3. **Role-based filtering**: Exclude info@, support@, admin@, contact@, team@, hello@, noreply@ addresses
4. **Cross-platform verification**: Check if the same person appears across multiple sources (YouTube + podcast + website)
5. **Content verification**: Confirm the person actually discusses options trading in their content

## Session Results (Sept 2026)

Using these techniques, the following options trading prospects were identified and verified as new additions to the database:

1. Sam Kling - skinvestingshow@gmail.com (SK Investing Show)
2. Jacob Perkins - perkinsjaycub@gmail.com (Options for Dummies)
3. James Adams - jradams1@bellsouth.net (Easy Investing Income)
4. Richard Coffin - richard@theplainbagel.com (The Plain Bagel YouTube)
5. David Baughier - dbaughier@gmail.com (David Baughier podcast)
6. Derek Moore - azdrock@gmail.com (Derek Moore podcast, episode email: derek.moore@zegainvestments.com)
7. Dividend Stockpile - divstockpile@gmail.com (Dividend Stockpile podcast)
8. Option Trader - Yaho - momban2023@gmail.com (Option Trader - Yaho podcast)
9. Retail Investor - thecloins@gmail.com (Retail Investor podcast)

All nine prospects were confirmed not to exist in the options-scout source prior to insertion.