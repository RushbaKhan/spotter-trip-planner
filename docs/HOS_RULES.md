# Spotter AI Assessment — HOS Rules Reference

## FMCSA Part 395 Rules Implemented

| Rule | Limit | Reset |
|------|-------|-------|
| Driving limit | 11 hours | 10 consecutive hours off-duty |
| Driving window | 14 hours from coming on duty | 10 consecutive hours off-duty |
| 30-minute break | Required after 8 cumulative driving hours | 30 consecutive minutes non-driving |
| 70-hour cycle | Max 70 on-duty hours in 8 days | 34-hour restart |

## Paper Log Format (from assessment video)

The daily log sheet includes:

1. **Date** and header fields (miles, driver info)
2. **24-hour grid** divided into 15-minute increments
3. **Four duty status rows:**
   - Line 1: Off Duty
   - Line 2: Sleeper Berth
   - Line 3: Driving
   - Line 4: On Duty (Not Driving)
4. **Remarks section** — city/state and activity at each status change
5. **Totals row** — must equal 24 hours

## Project-Specific Assumptions

- Average truck speed: 55 mph for time estimation
- Fuel stop: every 1,000 miles, 1 hour on-duty
- Pickup: 1 hour on-duty at pickup location
- Dropoff: 1 hour on-duty at dropoff location
- Deadhead leg skipped when current location is within 5 km of pickup
