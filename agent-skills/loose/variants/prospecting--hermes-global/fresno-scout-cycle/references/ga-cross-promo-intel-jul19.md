# GA Cross-Promotion Intel - Jul 19, 2026

## Target Record
| Field | Value |
|-------|-------|
| Name | Kasey Swafford-Forrest |
| Occupation | Registered Nurse |
| Location | Clovis, GA |
| Status | In oliabo_fresno pipeline |

## Cross-Promotion Opportunity
The Atlanta competitor event (Women's Wellness & Wealth Expo) on Aug 15, 2026 has no listed speaker. Fresno's Dream Big Fresno has Joe Morton (COO) as confirmed speaker — a competitive advantage for promotional messaging.

## Promotional Angle
```
"Why travel to Atlanta for the Women's Wellness event when you can meet Joe Morton (COO)
in Fresno on the same day? Dream Big Fresno offers the same wellness focus with
confirmed executive-level speaker access."
```

## SQL Query Used
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';
```

## Verified Sources Adding Contamination (Jul 19, 2026)
Additional sources identified in today's contamination audit:
| Source | Records | States |
|--------|---------|--------|
| migrated_clean:unified_agents|co_dora_roster | 9 | CO |
| unified_agents|fl_dbpr | 8 | FL |
| fl_agents | 7 | FL |
| npi_chicago_plainfield | 1 | IL |
| npi_atlanta_suburb | 1 | GA |

## Strategic Note
Only 1 GA record exists in the Fresno pipeline. GA-focused cross-promotion messaging should emphasize the Joe Morton speaker advantage over Atlanta's event which has no listed speakers.