"""FMCSA Hours of Service constants — 49 CFR Part 395."""

# Driving limits (§395.3(a))
MAX_DRIVE_HOURS = 11.0
MAX_WINDOW_HOURS = 14.0
BREAK_AFTER_DRIVE_HOURS = 8.0
BREAK_DURATION_MINUTES = 30

# Off-duty requirements (§395.3(a)(1))
MIN_OFF_DUTY_RESET_HOURS = 10.0

# Cycle limits (§395.3(b))
MAX_CYCLE_HOURS = 70.0
CYCLE_DAYS = 8
CYCLE_RESTART_HOURS = 34.0

# Project assumptions
FUEL_INTERVAL_MILES = 1000
FUEL_STOP_MINUTES = 60
PICKUP_MINUTES = 60
DROPOFF_MINUTES = 60

# Average truck speed for time estimation (mph)
AVG_TRUCK_SPEED_MPH = 55.0

# Log grid rounding (15-minute increments per paper log)
LOG_GRID_MINUTES = 15

# Duty status codes matching FMCSA log rows
OFF_DUTY = "OFF_DUTY"
SLEEPER_BERTH = "SLEEPER_BERTH"
DRIVING = "DRIVING"
ON_DUTY = "ON_DUTY"

DUTY_ROW = {
    OFF_DUTY: 1,
    SLEEPER_BERTH: 2,
    DRIVING: 3,
    ON_DUTY: 4,
}
