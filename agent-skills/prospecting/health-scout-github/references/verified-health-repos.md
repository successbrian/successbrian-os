# Verified Health Tech Repositories for GitHub Commit Harvesting

These repositories consistently yield health-conscious developers with verifiable contact information:

## Continuous Glucose Monitoring
- **nightscout/cgm-remote-monitor** - CGM in the Cloud web monitor
- **NightscoutFoundation/xDrip** - Open-source Android app for continuous glucose monitoring

## Open Source Artificial Pancreate Systems
- **bewest/decoding-carelink** - Decoding and tools for Carelink USB stick (OpenAPS)
- **androidaps/AndroidAPS** - Open source artificial pancreas system for Android

## Hybrid Closed-Loop Systems
- **LoopKit/Loop** - iOS artificial pancreas project
- **Tidepool-org/Loop** - Tidepool's Loop variant

## Glucose & Nutrition Trackers
- **GlucoseGaurdians/Glucose-Gaurdians** - Glucose tracking application
- **AroSwift/GlucoseTracker** - iOS glucose tracker
- **Coffeegerm/GlucoseGuide** - Glucose tracking and education
- **DarrenRiedlinger/glucose-tracker** - Simple glucose tracker

## Diabetes Management
- **murphy1/DiabDaily** - Diabetes management logbook
- **Marc-André Bombeck/HealthLog** - Health tracking application
- **Mukul Goyal/CarbMetSim** - Carbohydrate metabolism simulation

## Repository Selection Criteria
Prioritize repositories with:
- Recent activity (commits within last 30 days)
- Multiple active contributors
- Clear health-related focus in README/documentation
- Active issue/PR engagement

## Usage Notes
When harvesting from these repositories:
1. Extract commit author name and email via GitHub API
2. Filter out @users.noreply.github.com addresses
3. Validate emails appear personal/professional (not role-based like info@, support@)
4. Dedup by email before database insertion