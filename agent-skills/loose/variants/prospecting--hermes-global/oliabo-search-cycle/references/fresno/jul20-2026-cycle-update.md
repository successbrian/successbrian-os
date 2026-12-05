### Jul 20, 2026 Cycle Update
- Pipeline total: 117,598 (growth from 111,225)
- Null lead scores: 1,166 (stable)
- Email-verified CA: 57,027
- Wellness/fitness/health/nutrition CA: 1,784
- Out-of-state contamination: 254 (stable)
- Cross-promo ready records: 254

### IRS990 Contamination Deep Dive
| Pattern | Count | Notes |
|---------|-------|-------|
| "Fresno, TX" records | 50+ | IRS990 foundation names in TX |
| "Atlanta, TX" records | 20+ | IRS990 foundation names in TX |
| "Clovis, FL" records | 5+ | Same naming collision pattern |

### Cross-Promo Target Identified
- **Kasey Swafford-Forrest** - Clovis, GA - Registered Nurse (email available)
  - Target for Atlanta Women's Wellness event cross-promo messaging
  - Leverage Joe Morton (COO) speaker advantage vs Atlanta's no-listed-speaker

### Null Score Detection Pattern
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score IS NULL;
```
Note: Do NOT use `OR lead_score = ''` - smallint type throws syntax error.