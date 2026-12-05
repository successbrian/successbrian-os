# Fresno Scout Cycle - July 14, 2026 Execution Results

## Action Taken
- Relabeled 5,305 `chicago_search` leads (state='CA') to `fresno_search`
- Linked 11,878 pipeline entries to `oliabo_fresno`

## Source Counts (Post-Relabel)
| Source | Leads |
|--------|-------|
| fresno_search | 11,530 |
| npi_fresno | 7,907 |
| npi_fresno_metro | 7,754 |
| irs990 | 3,751 |
| npi_visalia | 2,164 |
| npi_clovis | 1,696 |
| thatsthem_relative | 1,052 |

## Wellness & Nutrition Professionals Found
| Occupation | Count |
|------------|-------|
| nutritionist | 73 |
| Dietitian, Registered | 22 |
| Health & Wellness Coach | 3 |

## Database Connection Pattern (Verified Jul 14)
For memory_writer connections via subprocess:
```python
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'memory_writer', '-d', 'ecosystem_central', '-c', sql], env=env)
```

## July 14 Key Findings
- NPI API returns data for fresno physicians (100 per page)
- chicago_search source contained 5,089 CA leads (mislabel - not IL)
- Pipeline grew from 39,160 to 57,359 after relabel
- Email coverage remains at 2.6% (1,499 primary_email)