# HN Algolia Email Extraction — Confirmed Empty (Sep 17, 2026)

## Finding
HN Algolia user profiles contain ZERO personal email addresses for blog-intent users. This was confirmed across 25+ profiles checked including: timr, drakerossman, mmastrac, tptacek, rukshan, rayalez, arnon, Ben_Adams, Lozzer1000, acorbi, lilianmu, emcf, sharpshoot, and all HN story commenters from Ask HN blog threads.

## Why This Happens
HN user profiles have an `about` field where users MAY write about themselves, but bloggers who write about blogging specifically do NOT include their email in this field. The HN Algolia API and Firebase API both return this field. Story authors about blogging specifically have no email in their profile.

## What to Do Instead
When HN Algolia finds blog-intent stories but story authors have no email:
1. Navigate to the story URL via browser_navigate
2. Check the blog's `/about/` or `/contact/` page for mailto links
3. Use browser_console: `Array.from(document.querySelectorAll('a[href^="mailto:"]')).map(a => a.href)`

This is how Alexey Guzey (alexey@guzey.com from guzey.com/contact) and Nick Janetakis (nick.janetakis@gmail.com from nickjanetakis.com/about) were found — their HN profiles had no emails, but their blog about/contact pages had explicit personal mailto links.

## Critical Note: NEVER browser_navigate hn.algolia.com URLs
HN Algolia API URLs render as empty forms in the browser (single checkbox). ALWAYS use Python urllib for Algolia API calls. This was the #1 time-waste in the Sep 16 session.

## Working HN Method
Use Python urllib for HN Algolia API (NOT browser) to find story URLs, then use browser_navigate on the story author's personal blog about/contact page for email extraction.
