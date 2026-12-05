# Atlanta Event Intel & Scout Status (Jul 20, 2026 Verification)

## Atlanta Scout (oliabo-atlanta) Status
| Field | Value |
|-------|-------|
| Hub Status | OFFLINE |
| Host | k11-alpha |
| Role | atlanta-scout |
| Pipeline Leads | 100 total |
| GA Wellness/MLM Leads | 0 |

## August 15 Events in Georgia
| Event | City | Date |
|-------|------|------|
| Women's Wellness & Wealth Expo & Retreat | Atlanta | Aug 15, 2026 |

## Cross-Promo Assessment
- **Scout Status**: OFFLINE (status=offline on hub)
- **GA Leads**: 0 (below threshold)
- **Competitor Event**: Same-day event in Atlanta on Aug 15
- **Verdict**: Cross-promo NOT viable — no GA wellness/MLM leads, scout offline, and competitor event exists

## Query Used
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
-- Result: 100

SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) IN ('GA') AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%mlm%' OR p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%' OR p.occupation ILIKE '%scentsy%');
-- Result: 0
```