# Faith-Based MLM Vertical — Detection Patterns

Opened Cycle #363. Faith-based MLM distributors are a massive subculture — Christian network marketing groups, church-based MLM circles (Herbalife church groups, Mary Kay Sunday school networks, etc.).

## Detection Signals

### Email Prefix Patterns
- **"afaith"** prefix (e.g., afaithgibson@yahoo.com) — explicit faith signal
- **"grace"** prefix — common evangelical signal
- **"blessed"**, **"saved"**, **"redeemed"** — high-confidence faith signals
- **"psalm"**, **"proverb"**, **"gospel"** — scripture-based
- **"amen"**, **"hallelujah"**, **"worship"** — worship-based

### Biblical First Names
Strong signals (Old Testament): Mahlon, Ruth, Esther, Daniel, David, Sarah, Rachel, Leah, Naomi, Boaz, Elijah, Isaiah, Jeremiah, Ezekiel, Nehemiah, Job, Moses, Aaron, Joshua, Caleb, Gideon, Samson, Solomon, Abraham, Isaac, Jacob, Joseph, Benjamin, Reuben, Judah

Strong signals (New Testament): Peter, Paul, John, James, Matthew, Mark, Luke, Timothy, Titus, Andrew, Philip, Thomas, Bartholomew, Stephen, Lydia, Priscilla, Phoebe, Mary, Martha, Elizabeth, Anna, Tabitha/Dorcas

### Provider + Name Combinations
- **Biblical name + AOL**: Ultra-high confidence — 25+ year Christian networker. This person has been collecting church contacts since the 1990s dial-up era.
- **Biblical name + Yahoo**: High confidence — established faith-based networker (15+ years)
- **Biblical name + Hotmail**: High confidence — OG Christian immigrant networker
- **"Faith" word + legacy provider (AOL/Yahoo/Hotmail)**: Very high confidence

### Why This Matters for Got Backup

Faith-based MLM distributors:
1. **Value preparedness** — Got Backup's "protect your income" message resonates with faith-based preparedness values
2. **Trust church networks** — one conversion = entire congregation exposure
3. **Multi-generational** — church networks span grandparents to grandchildren
4. **Stable income but vulnerable** — many faith-based MLM distributors are single-income households; one health event collapses everything
5. **Share freely** — faith communities share recommendations without skepticism

## Deployment Strategy

When deploying faith-based leads:
- **Lead with the protection angle**: "Protect what God has blessed you with"
- **Family coverage resonates**: faith-based households are typically larger
- **Church network effect**: mention that Got Backup covers entire households — spreads through church groups naturally
- **Don't lead with "MLM"**: lead with "income protection" — faith-based distributors often don't identify as MLM-first

## Query Pattern

```sql
-- Find faith-based signals in oliabo_leads
SELECT id, first_name, last_name, email, taxonomy_description
FROM public.oliabo_leads
WHERE first_name IS NOT NULL
  AND email IS NOT NULL
  AND (status IS NULL OR status NOT IN ('deployed', 'dead'))
  AND (
    -- Biblical first names
    first_name IN ('Mahlon','Ruth','Esther','Daniel','David','Sarah',
      'Rachel','Leah','Naomi','Elijah','Isaiah','Jeremiah','Joshua',
      'Caleb','Solomon','Abraham','Isaac','Jacob','Joseph','Peter',
      'Paul','John','James','Matthew','Mark','Luke','Timothy','Lydia',
      'Priscilla','Mary','Martha','Elizabeth','Anna','Stephen','Andrew',
      'Philip','Thomas','Gideon','Samson','Aaron','Moses','Job')
    OR
    -- Faith prefixes in email
    email ILIKE 'afaith%' OR email ILIKE '%grace%' OR email ILIKE '%blessed%'
    OR email ILIKE '%faith%' OR email ILIKE '%amen%' OR email ILIKE '%psalm%'
  )
  AND (
    -- Legacy providers (strong subset)
    email ILIKE '%@aol.com' OR email ILIKE '%@yahoo.com' 
    OR email ILIKE '%@hotmail.com' OR email ILIKE '%@msn.com'
    OR email ILIKE '%@netzero%' OR email ILIKE '%@earthlink%'
  )
ORDER BY id DESC;
```
