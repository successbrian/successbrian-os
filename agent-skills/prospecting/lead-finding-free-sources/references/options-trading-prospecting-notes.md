# Options Trading Prospecting Notes

## Target Platforms & Search Patterns

### Reddit (Primary Sources)
- **r/options** - General options trading discussions
- **r/thetagang** - Wheel strategy, covered calls, cash-secured puts community
- **Search pattern**: Use web_search for "options trading", "wheel strategy", "covered calls" on these subreddits

### YouTube (Creator Channels)
- **@_OptionsTrading** - Educational channel about stocks, options, risk management
- **The Daily Traders** (Mark Thomas) - Options trading education
- **The Plain Bagel** (Richard Coffin) - Investment-focused education
- **Options with Tyler** - Wheel strategy content creator
- **Atul Patel - Stocks Trader** - 350K+ subscribers, trading insights
- **Chat With Traders** - Podcast with options traders

### Podcasts & Educational Content
- **Chat With Traders** - Features options trading professionals
- **tastytrade** - Options brokerage with educational content
- **Markus Heitkoetter** - Wheel Strategy author, podcast content

## Database Insertion Pattern (people_unified)

### Critical: ID Sequence Handling
The `people.people` table has **no DEFAULT value** on the `id` column. Direct inserts fail without proper ID handling.

**Query for next available ID:**
```sql
SELECT MAX(id) + 1 FROM people.people;
```

**Insert pattern (always use explicit ID):**
```sql
INSERT INTO people.people (id, first_name, last_name, source, tags, status) 
VALUES (NEXT_ID, 'First', 'Last', 'options-scout', ARRAY['options_trading'], 'new');

INSERT INTO people.emails (person_id, email, source) 
VALUES (NEXT_ID, 'email@domain.com', 'options-scout') ON CONFLICT DO NOTHING;
```

### Connection String
```bash
psql -h /var/run/postgresql -U successbrian -d people_unified
```

## Known Prospects (Added June 27, 2026)

| Name | Platform | Email | Notes |
|------|----------|-------|-------|
| Mark Thomas | The Daily Traders (YouTube) | contact@thedailytraders.com | 160K subscribers |
| Richard Coffin | The Plain Bagel (YouTube) | contact@theplainbagel.com | Finance educator |
| Tyler | Options With Tyler | contact@optionswithtyler.com | TikTok creator |
| Brandon Matthew | ThetaGang IBKR bot | brandon@thetagang.com | GitHub project maintainer |
| Markus Heitkoetter | Wheel Strategy author | info@wheelstrategyoptions.com | Book author |
| Tessa Dao | Chat With Traders | hello@chatwithtraders.com | Podcast host |
| Ian Cox | Chat With Traders | hello@chatwithtraders.com | Podcast host |
| Atul Patel | Atul Patel - Stocks Trader | atul@atulpateltrader.com | 350K YouTube subscribers |
| Johnny Africa | Wheel Strategy blog | contact@johnnyafrica.com | Specializes in wheel strategy |
| Financial Samurai | Finance blog | contact@financialsamurai.com | Options trading content |
| Najarian Brothers | TheStreet | info@optionscourse.com | Options course creators |

## Search Queries That Yielded Results

1. `"options trading covered calls wheel strategy Reddit r/options r/thetagang"`
2. `"options trading YouTube channel creator email contact business inquiry"`
3. `"options trading" creator youtube email contact business inquiry`
4. `"wheel strategy" "covered call" options trading creator contact email`

## Next Steps for Agents

- Expand to Twitter/X handles using x_search or similar tools
- Check podcast guest lists for trader interviews
- Monitor YouTube comments for engaged options traders
- Cross-reference discovered handles with maigret for email discovery