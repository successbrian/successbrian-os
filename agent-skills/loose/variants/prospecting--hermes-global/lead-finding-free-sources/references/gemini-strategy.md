# Gemini Lead Generation Strategy — June 10, 2026

## Source-First Architecture

Stop broad keyword searching. Pull from high-density hubs and direct data feeds instead.

## 1. High-Density Forums for MLM/Wellness Entrepreneurs

Target "refugees" not "enthusiasts" — people who left a system are looking for the next path.

- **r/antiMLM** — Primary hub. Tags: "Story", "My Experience". Keywords: "moving to", "what next", "affiliate marketing"
- **r/Entrepreneur / r/smallbusiness** — Existing builders. Keywords: "health and wellness platform", "affiliate program", "looking for a co-founder"
- **r/sidehustle** — Income seekers. Keywords: "passive income", "monthly subscription"

## 2. MN Business News RSS Feeds (Replace SearXNG for Monitoring)

- MPR Business RSS (free, public)
- Minneapolis/St. Paul Business Journal RSS (premium headlines free)
- City government RSS: Business & Development feeds (Blaine, Maple Grove, Eden Prairie)
- Use RSS-to-JSON gateway if Python/XML parsing is inconvenient

**Process:** Pull headlines → extract company names + executives → filter for "change" events only (opening, hiring, expansion).

## 3. International Business Registry APIs

| Country | API | Notes |
|---------|-----|-------|
| Denmark | cvrapi.dk | Most open in EU, includes shareholders |
| Estonia | rik.ee | High digital transparency |
| New Zealand | companies-register.companiesoffice.govt.nz | Free API with officer data |
| Canada (Ontario/BC) | ontario.ca | Open data access |
| UK | Companies House API | Free, well-documented |

If a lead doesn't exist in these registries, mark as "unverified."

## Strategy Summary

1. Stop searching broad keywords — pull from RSS feeds of business journals and city planning boards
2. Filter for "Change" events only — opening, hiring, expansion
3. Use Nordic/UK/NZ APIs as "verified" source for international leads
