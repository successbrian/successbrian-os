# Appointment-Based Modeling for Service Businesses

This reference describes the appointment-based modeling approach implemented in the water heater opportunity analysis system.

## Core Concept
For service-based businesses (especially emergency services), think in terms of **daily appointment capacity** rather than annual job targets. This aligns with how service businesses actually operate: they have a limited number of service slots per day.

## Key Parameters

### Daily Appointment Target
- **Definition**: Number of qualified appointments the business can handle per day
- **Typical Range**: 1-2 appointments/day for a single technician/service vehicle
- **Modeling Approach**: Use midpoint (1.5) for conservative planning, or model as range
- **Validation**: Verify actual capacity through small tests (e.g., Google Ads test campaign)

### Working Days per Year
- **Definition**: Number of days per year the business operates
- **Considerations**: 
  - Emergency services often operate 365 days (plumbing, HVAC, water heater failures happen year-round)
  - Seasonal variations may affect demand but not capacity
  - Default: 365 days
- **Adjustment**: Can reduce for businesses with seasonal closures or limited hours

### Annual Appointment Capacity
- **Calculation**: daily_appointment_target × days_per_year
- **Example**: 1.5 appointments/day × 365 days = 547.5 appointments/year

### Appointment-to-Job Conversion Rate
- **Definition**: Percentage of qualified appointments that result in completed jobs
- **Factors Affecting Conversion**:
  - Pre-qualification depth (fuel type, tank size, emergency timing)
  - Exclusivity (shared leads convert 10-15%, exclusive bookings 40-60%)
  - Scheduling success (ability to place homeowner directly on calendar)
- **Typical Range**: 
  - Raw leads (name/phone only): 10-15%
  - Pre-qualified & scheduled: 40-60%+
  - **Modeling Assumption**: 50% (midpoint of strong pre-qualification)
- **Validation**: Track actual conversion from small test campaigns

### Annual Completed Jobs
- **Calculation**: annual_appointment_capacity × appointment_to_job_conversion_pct
- **Example**: 547.5 appointments × 50% = 273.75 → 274 jobs/year (rounding as appropriate)

## Financial Integration

### Lead Generator Revenue Model
- **Revenue per Job**: Based on commission structure
  - Flat fee model: $100-$350 per completed installation
  - Percentage model: 8%-12% of total invoice
  - Tiered flat fee: Different rates for standard vs complex installations
- **Average Revenue per Job**: 
  - Calculate weighted average based on service mix
  - Example: 85% standard tank ($150) + 15% tankless ($250) = $165 average
- **Annual Revenue**: annual_completed_jobs × average_revenue_per_job
- **Monthly Revenue**: annual_revenue / 12

### Cost Structure
- **Marketing Cost**: Monthly budget for lead generation (Google Ads, etc.)
- **Other Costs**: Software, subscriptions, administrative overhead
- **Total Monthly Cost**: marketing_cost + other_costs
- **Monthly Profit**: (annual_completed_jobs/12) × average_revenue_per_job - total_monthly_cost

### Key Metrics
- **ROI %**: (annual_profit / annual_investment) × 100
  - Annual investment = total_monthly_cost × 12
- **Payback Period**: annual_investment / monthly_profit (months)

## Validation Approach
1. **Small Test Campaign**: Run $20-100 Google Ads test targeting emergency service searches
2. **Measure**: Cost per appointment, appointment-to-job conversion rate, cost per job
3. **Refine Model**: Adjust daily_appointment_target, appointment_to_job_conversion_pct, and cost assumptions based on actual data
4. **Scale Decision**: Proceed if test shows acceptable ROI and payback period

## Implementation in Database Schema
Added to `financial_projections` table:
- `daily_appointment_target` (numeric)
- `days_per_year` (integer) 
- `annual_appointment_target` (numeric, calculated)
- `appointment_to_job_conversion_pct` (numeric)
- `jobs_per_year` (derived in queries: annual_appointment_target * appointment_to_job_conversion_pct / 100)
- Cost and revenue fields updated to reflect appointment-based calculations

## Usage Pattern
1. Define target daily appointments based on service capacity
2. Set working days per year (typically 365 for emergency services)
3. Estimate appointment-to-job conversion based on qualification depth
4. Calculate annual job capacity
5. Apply commission structure to determine revenue per job
6. Subtract monthly costs to determine profitability
7. Calculate ROI and payback for investment decision

## Example: Water Heater Replacement Service
- Daily Appointment Target: 1.5
- Days Per Year: 365
- Annual Appointment Capacity: 547.5
- Appointment-to-Job Conversion: 50%
- Annual Completed Jobs: 274
- Average Fee per Job: $165.00
- Annual Revenue: $45,210.00
- Monthly Marketing Budget: $300-$500 (scenario dependent)
- Other Monthly Costs: $100-$150
- Monthly Profit: $920-$3,367.50 (scenario dependent)
- ROI: 230%-841%
- Payback: 1.43-5.22 months

This appointment-based approach provides a realistic, actionable framework for evaluating service business opportunities, aligning financial modeling with actual service delivery constraints.