"""Trip planning orchestration."""

from __future__ import annotations

from datetime import datetime

from hos.scheduler import HOSScheduler
from hos.types import TripPlan
from maps.geocoding import geocode
from maps.routing import route_between, should_skip_deadhead


def plan_trip(
    current_location: str,
    pickup_location: str,
    dropoff_location: str,
    current_cycle_used_hrs: float,
    departure_at: datetime | None = None,
) -> TripPlan:
    current = geocode(current_location)
    pickup = geocode(pickup_location)
    dropoff = geocode(dropoff_location)

    deadhead = None
    if not should_skip_deadhead(current, pickup):
        deadhead = route_between(current, pickup)

    main_leg = route_between(pickup, dropoff)

    scheduler = HOSScheduler(
        current=current,
        pickup=pickup,
        dropoff=dropoff,
        deadhead_leg=deadhead,
        main_leg=main_leg,
        cycle_used_hrs=current_cycle_used_hrs,
        departure=departure_at,
    )
    return scheduler.plan()
