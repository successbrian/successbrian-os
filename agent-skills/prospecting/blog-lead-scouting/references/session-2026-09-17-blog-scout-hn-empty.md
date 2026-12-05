# HN Algolia Blog-Intent Story Search — Empty Results (Sep 17, 2026)

## What Was Tested

9 HN Algolia story searches across blog-intent queries, 10 hits each = ~90 story authors checked via Firebase REST API for email in `about` field.

| Query | Hits Checked | Emails Found |
|-------|-------------|-------------|
| how to start a blog | 10 | 0 |
| start a blog 2026 | 10 | 0 (1 non-personal: mukba.ng) |
| blogging for beginners | 9 | 0 |
| grow blog audience | 10 | 0 |
| blog monetization | 10 | 0 |
| make money blogging | 10 | 0 |
| blog traffic tips | 10 | 0 |
| blogging tips | 10 | 0 |

**Result: 0 personal emails across all blog-intent HN story authors.**

## High-Karma Authors Checked

| Author | Karma | About Field | Email Found |
|--------|-------|------------|-------------|
| timr | 31687 | PhD in comp bio, left science | None |
| arnon | 2002 | arnon.dk link, marketing/growth | None |
| sharpshoot | 2253 | yc w08, Quid, Muse.ai | None |
| drakerossman | 659 | drakerossman.com, protonmail | None (has [at] format) |
| iio7 | 1120 | (empty) | None |
| arash9k | 6 | (empty) | None |
| Lozzer1000 | 10 | Copywriter, father of three | None |

## Key Insight

HN Algolia **story search** for blog-intent terms + Firebase profile extraction is NON-VIABLE for blog-scout. All story authors were already in the DB from other sources (GitHub contributor harvesting, author/about page extraction).

**Distinction**: HN technical bloggers (drakerossman, tptacek, mmastrac, ray.alez, rukshan) CAN have emails in their HN profiles. HN story authors about starting/growing/monetizing blogs specifically do not.

## Recommendation

When HN Algolia returns blog-intent stories, skip the Firebase check and go directly to the story URL → blog about/contact page for mailto extraction. Do not spend cron time on Firebase profile checks for blog-intent stories.
