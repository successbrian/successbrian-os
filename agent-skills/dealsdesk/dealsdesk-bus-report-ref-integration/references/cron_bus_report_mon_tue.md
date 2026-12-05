# Cron Job Updates for Bus Report (Mon/Tue Only)

These are the exact cronjob update commands used to adjust the bus report schedule to run only on Mondays and Tuesdays, aligned with the new 7:00-15:30 Crew 2 schedule.

## Commands Run

### 1. Update Morning Bus Report
```bash
cronjob action=update job_id=02bb7969957b schedule="45 4 * * 1,2"
```
- **Job ID**: `02bb7969957b` (altair-morning-bus-report)
- **Old Schedule**: `30 6 * * 1-5` (06:30 am Mon-Fri)
- **New Schedule**: `45 4 * * 1,2` (04:45 am Mon & Tue only)
- **Purpose**: Provides the brief before the 5:15 am Chaska bus pickup

### 2. Update Daily/Evening Bus Report  
```bash
cronjob action=update job_id=66e8d61a1091 schedule="35 15 * * 1,2"
```
- **Job ID**: `66e8d61a1091` (altair-daily-bus-report)
- **Old Schedule**: `30 16 * * 1-5` (04:30 pm Mon-Fri)
- **New Schedule**: `35 15 * * 1,2` (03:35 pm Mon & Tue only)
- **Purpose**: Hits right after the 3:30 pm shift ends

## Verification
After running these commands, you can verify the changes with:
```bash
cronjob action=list | grep -E "(02bb7969957b|66e8d61a1091)"
```

This should show:
- Job `02bb7969957b`: schedule `45 4 * * 1,2`
- Job `66e8d61a1091`: schedule `35 15 * * 1,2`

## Context
These changes were made because Brian only rides the bus on Mondays and Tuesdays (to/from Idemia shifts). The rest of the week he works from home for Crew 2. The bus report cron jobs now align precisely with his actual bus-riding days, preventing unnecessary runs on Wed-Sun.