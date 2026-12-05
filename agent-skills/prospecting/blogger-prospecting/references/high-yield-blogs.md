# High-Yield Blog Sites for Author/About Page Extraction

## Confirmed (email found on about/contact page)
| Site | Person | Email | Source Page |
|------|--------|-------|-------------|
| BloggersPassion | Anil Agarwal | anil@bloggerspassion.com | /contact/ |
| SmittenKitchen | Deb Perelman | deb@smittenkitchen.com | /about/ |
| Kottke | Jason Kottke | jason@kottke.org | /about/ |
| SallysBakingAddiction | Sally McKenney | sally@sallysbakingaddiction.com | /about/ |
| DaringGourmet | Kimberly Killebrew | kimberly@daringgourmet.com | /about/ |
| Flavio Copes | Flavio Copes | flavio@flaviocopes.com | /contact/ + /about/ |

## HN Author Profiles — Email via About Field (Sep 19 2026)
Found via HN Algolia story search → HN user profile `/v1/users/{handle}` → email in about field. Fastest method for cron runs.
| HN Handle | Name | Email | HN Karma | Blog |
|-----------|------|-------|----------|------|
| davidw | David Welton | davidw@dedasys.com | 68,918 | davids-book-reviews.blogspot.com |
| aavshr | Aavash | hi@aavash.com | 497 | aavash.com |
| joaonmatos | João Matos | me@joaonmatos.com | 134 | blog.joaonmatos.com |
| jasonkester | Jason Kester | jason@expatsoftware.com | 23,132 | expatsoftware.com |
| thsnyder | Tom Snyder | tom.snyder627@gmail.com | — | tomsnyder.blog |

## Medium Yield (author named, no email found)
- David Lebovitz (davidlebovitz.com) — 9 cookbook author, 20yr blogger, contact form only
- Love and Lemons (loveandlemons.com) — Jeanine Donofrio, NYT Bestseller, contact form only
- Tastes Better From Scratch (tastesbetterfromscratch.com) — Lauren Allen, 10M readers, contact form only
- Gimme Some Oven (gimmesomeoven.com) — Ali (no last name visible), no email found
- ProBlogger (problogger.com) — Darren Rowse, contact form only
- Copyblogger (copyblogger.com) — Brian Clark, help@ only (role-prefixed, rejected)

## Notes
- All confirmed emails were published explicitly on about/contact pages as personal contact methods
- Publisher emails (RandomHouse, Penguin RandomHouse, etc.) are NOT blogger prospects
- Contact form-only sites have not yielded emails — skip to next site after 2-3 attempts
- **Bot detection (Sep 2026)**: Many major sites now use Cloudflare/PerimeterX challenges — SimplyRecipes, TheKitchn, Epicurious, SallysBakingAddiction all blocked. Try alternative sites or GitHub method instead.
- **GitHub method effective**: When bot detection blocks about pages, use GitHub topic search (see skill body for method). Found 7 new prospects on first run from `topic:personal-blog`, `topic:blog`, `topic:indieweb`, `topic:personal-website`, `topic:notes`.
- **HN author profiles as email source**: 5/30+ HN story authors had usable emails in about fields (Sep 19 2026). Check HN profiles via `/v1/users/{handle}` FIRST before visiting external about pages — faster than page-by-page navigation. DO NOT skip HN profile checks — scan ALL story authors, not just high-karma ones.
- **Dead/down sites (Sep 2026)**: breatheweb.com (DNS fail), exceptionnotfound.net (522 timeout), highfade.com (timeout), infoforstart-business.blogspot.com (blog removed by Google), a1ho.com/about (404). Skip these when encountered.
- **Flavio Copes confirmed live (Sep 19 2026)**: flavio@flaviocopes.com accessible from both /contact and /about pages. Already in DB (3 prior blog-scout records).