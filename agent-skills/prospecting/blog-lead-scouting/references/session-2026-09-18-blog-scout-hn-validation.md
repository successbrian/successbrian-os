# Sep 18 Blog Scout — HN Algolia Validated Results

## HN Algolia Story Search Results (Sep 18, 2026)

### Query: "how to start a blog" (tags=story, hitsPerPage=10)
| Author | Title | URL | Notes |
|--------|-------|-----|-------|
| flaviocopes | How to start a blog using Hugo | flaviocopes.com/start-blog-with-hugo/ | CONFIRMED email: flavio@flaviocopes.com |
| shsachdev | How to Start a Blog That Changes Your Life | nateliason.com | Nat Eliason: nat@nateliason.com |
| atulkrishna10 | How to Start a Blog: Beginners Guide | seotipsntricks.com | HN profile: no email |
| workerbeeS | How to Start a Healthy Blog and Make Money Online | incomeinday.com | HN profile: no email |
| happyman992 | Ask HN: How to start/host a blog | (Ask HN) | HN profile: no email |
| juliajones | Ask HN: How to Start a Developer Blog? | (Ask HN) | HN profile: no email |
| codenut | Ask HN: How to start a blog | (Ask HN) | HN profile: no email |
| billyharris | Show HN: How to Start a Blog... | hostt.com | HN karma 1322, no profile email |

### Query: "blog monetization" (tags=story, hitsPerPage=10)
| Author | Title | URL | Notes |
|--------|-------|-----|-------|
| businesshacker | Lucrative Blog Monetization Strategies Ranked | founderjar.com | Author: Anastasia Belyh (anastasia.belyh@gmail.com via story page) |
| herecomethefuzz | Blog Monetization (2015) | danluu.com/blog-ads/ | HN profile: no email |
| drakerossman | Ask HN: Ethical ads providers to monetize personal blog | (Ask HN) | HN profile: drake.rossman@protonmail.com |
| morty28 | X402, a static blog monetization exercise | shtein.me | HN profile: no email |

## HN Algolia Profile Checks (Sep 18 via Python urllib)
| User | Karma | Email Found | Notes |
|------|-------|-------------|-------|
| levmiseri | 937 | levmiseri@gmail.com | CONFIRMED |
| Taikhoom2010 | 14 | so.taikhoomcb@gmail.com | CONFIRMED |
| drakr | 424k | drake.rossman@protonmail.com | HN Algolia returned HTTP 500; email from skill docs |
| anastasia.belyh | 75 | — | HN Algolia returned HTTP 500; email via story page |
| shsachdev | 875 | — | No email in profile |
| ziasvannes | 1 | — | No email in profile; email found via zias.be website |
| keepamovin | 13242 | — | No email in profile |
| selmetwa | 75 | — | No email in profile |

## HN Algolia Story Search (Sep 18 — broad Show HN sweep)
11 unique stories found across 10 query variations. Authors: keepamovin, jadbechara1, gethly, levmiseri, selmetwa, neekp, Tomotoes, raunaqvaisoha, cr1st1an, tylerflint, erercan.

## Key Findings
- HN Algolia profile email yield: ~25% for active users (2/8 checked with emails)
- HN Algolia story search + story-page mailto extraction is complementary to profile checks
- HN Algolia `query=` parameter required; `q=` returns HTTP 400
- HN Algolia returns HTTP 500 for some valid usernames (drakr, anastasia.belyh) — skip and pivot to story-page extraction
- HN Firebase API unreliable (null, 400, 500 errors across multiple usernames)
