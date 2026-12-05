# SearXNG Fresno Unreliability — Verified Aug 15, 2026

## Test Summary
15 SearXNG queries executed for Fresno metro wellness/MLM discovery. All returned non-local results.

## Queries Tested
1. Fresno wellness coach
2. Fresno health coach
3. Fresno network marketing
4. Fresno MLM consultant
5. Fresno fitness studio owner
6. Fresno nutritionist
7. Clovis CA wellness
8. Visalia CA health coach
9. Fresno chiropractor
10. Fresno massage therapist
11. Fresno yoga studio
12. Fresno personal trainer
13. Madera CA wellness
14. Tulare CA health
15. Hanford CA fitness

## Result Pattern
Every query returned the same types of non-local results:
- Wikipedia pages (Fresno, California)
- Czech sites (mindset.cz, slevomat.cz, kudyznudy.cz)
- TripAdvisor (Fresno attractions)
- City government portals (fresno.gov)
- VisitCalifornia.com
- Google Play Store apps

## Zero Actionable Leads
No result URLs contained:
- Local business websites with contact info
- Personal blogs with emails
- LinkedIn profiles
- Instagram profiles
- Phone numbers or email addresses

## Conclusion
SearXNG is **not a viable discovery source** for Fresno metro. Do not retry these queries. Pivot to NPI API (already saturated) or existing pipeline enrichment.

## Why It Fails
Fresno-specific queries appear to route to generic/non-local indexes. The SearXNG instance at `100.118.196.66:8888` returns results but they are not geographically relevant to Fresno, CA.
