# Forex Scout Session: Aug 26, 2026 - Today-Window Productivity

## Key Findings

1. **Today-Window Remains Productive**: Despite 6-8 sibling forex-scout runs earlier today (Aug 26), the `created:>2026-08-25` window yielded 6 fresh prospects:
   - Zolani Makuva <ST10205354@imconnect.edu.za> (zolanikgosi/XAUUSD-Chart-Editor)
   - Miraziz Erkinaliyev <ime37me@gmail.com> (miraziz-Developer/forex-ai-analyst)
   - Sobhan Asadi <sobhan.asadi2021@gmail.com> (sobhanasadi2021-debug/forex-bot)
   - Akhil Verma <akhverm@gmail.com> (ak495867/Quantfx)
   - Frank Letsu <frankletsu60@gmail.com> (Frankenstein256/forex-ai-bot)
   - Jella Balakrishna <jellabalakrishna67@gmail.com> (rakki2024/forex-rl-bot)

2. **JSON Parsing Issues**: GitHub API responses sometimes contain control characters that break JSON parsing. Solution: Clean responses with `re.sub(r'[\\x00-\\x1f\\x7f]+', ' ', raw)` before parsing.

3. **Users API for Real Names**: When git author is handle-only (e.g., "zolanikgosi"), use GitHub Users API to get real name ("Zolani Makuva"). Always verify 2+ chars for first and last name.

4. **Institutional Emails**: South African institutional emails like ST10205354@imconnect.edu.za are valid when paired with real name from Users API.

5. **Name Patterns Observed**:
   - South African: Zolani Makuva (institutional email)
   - Uzbek: Miraziz Erkinaliyev (from Users API)
   - Persian: Sobhan Asadi, Jella Balakrishna (from email local-part)
   - Indian: Akhil Verma
   - Western: Frank Letsu

## Methodology Used
- Bare single-word GitHub queries: forex, mt5, xauusd, mql5, metatrader, smc, xau, gold, scalper
- Date window: `created:>2026-08-25` (today-only)
- Language filter: python (to reduce noise)
- Clone depth: 5
- Email extraction: `git log --all --format='%an <%ae>'` filtered to exclude noreply addresses
- Name validation: First and last name must be 2+ chars each
- Email validation: Must contain @ and valid domain, not noreply/example addresses
- DB deduplication: Check `people.emails` with lower(email) before insertion

## Results
- 6 fresh prospects inserted into people.people (IDs 269815008-269815013)
- All prospects tagged with {forex, trading, developer}
- Verified via SELECT query showing correct joins
- No duplicates found (checked against existing emails)

## Recommendations for Future Sessions
- Today-window (`created:>YESTERDAY`) remains viable even after multiple sibling runs
- Always clean GitHub API JSON responses before parsing
- Use Users API to resolve handle-only git names to real names
- Consider institutional emails valid when paired with real name
- Continue to avoid noreply-only emails and single-name prospects