"""Greedy HOS event-loop scheduler."""

from __future__ import annotations

from datetime import datetime, timedelta
from math import ceil

from .clocks import HOSClocks
from .constants import (
    AVG_TRUCK_SPEED_MPH,
    BREAK_DURATION_MINUTES,
    CYCLE_RESTART_HOURS,
    DRIVING,
    DROPOFF_MINUTES,
    FUEL_INTERVAL_MILES,
    FUEL_STOP_MINUTES,
    MIN_OFF_DUTY_RESET_HOURS,
    OFF_DUTY,
    ON_DUTY,
    PICKUP_MINUTES,
    SLEEPER_BERTH,
)
from .types import GeoPoint, HOSEvent, RouteLeg, TripPlan, TripStop


def _hours_to_drive(miles: float) -> float:
    return miles / AVG_TRUCK_SPEED_MPH


def _add_event(
    events: list[HOSEvent],
    duty: str,
    start: datetime,
    duration_hrs: float,
    location: str,
    remark: str = "",
    stop_type: str = "",
    miles: float = 0.0,
    lat: float | None = None,
    lng: float | None = None,
) -> datetime:
    end = start + timedelta(hours=duration_hrs)
    events.append(
        HOSEvent(
            duty_status=duty,
            start=start,
            end=end,
            location=location,
            remark=remark,
            stop_type=stop_type,
            miles=miles,
            lat=lat,
            lng=lng,
        )
    )
    return end


class HOSScheduler:
    """Plans a trip respecting FMCSA HOS rules."""

    def __init__(
        self,
        current: GeoPoint,
        pickup: GeoPoint,
        dropoff: GeoPoint,
        deadhead_leg: RouteLeg | None,
        main_leg: RouteLeg,
        cycle_used_hrs: float,
        departure: datetime | None = None,
    ):
        self.current = current
        self.pickup = pickup
        self.dropoff = dropoff
        self.deadhead_leg = deadhead_leg
        self.main_leg = main_leg
        self.clocks = HOSClocks(cycle_used_hrs=cycle_used_hrs)
        self.events: list[HOSEvent] = []
        self.stops: list[TripStop] = []
        self.warnings: list[str] = []
        self.now = departure or datetime.now().replace(second=0, microsecond=0)
        # Round to next 15-minute boundary
        minute = self.now.minute
        rounded = ((minute // 15) + 1) * 15
        if rounded >= 60:
            self.now = self.now.replace(minute=0, second=0) + timedelta(hours=1)
        else:
            self.now = self.now.replace(minute=rounded % 60, second=0)
        self.total_drive_hrs = 0.0
        self.total_miles = 0.0
        self.is_legal = True
        self.not_legal_reason = ""
        self._position = current
        self._miles_since_fuel = 0.0

    def plan(self) -> TripPlan:
        self.clocks.on_duty = True

        if self.deadhead_leg and self.deadhead_leg.distance_miles > 5:
            self._drive_leg(
                self.deadhead_leg,
                remark_prefix="Deadhead to pickup",
            )
            if not self.is_legal:
                return self._build_result()

        # Pickup — 1 hour on duty
        self._on_duty_stop(
            PICKUP_MINUTES / 60,
            self.pickup.label,
            self.pickup.lat,
            self.pickup.lng,
            "Pickup — loading freight",
            "PICKUP",
        )
        if not self.is_legal:
            return self._build_result()

        self._drive_leg(self.main_leg, remark_prefix="En route to delivery")
        if not self.is_legal:
            return self._build_result()

        # Dropoff — 1 hour on duty
        self._on_duty_stop(
            DROPOFF_MINUTES / 60,
            self.dropoff.label,
            self.dropoff.lat,
            self.dropoff.lng,
            "Dropoff — unloading freight",
            "DROPOFF",
        )

        return self._build_result()

    def _drive_leg(self, leg: RouteLeg, remark_prefix: str) -> None:
        miles_remaining = leg.distance_miles
        dest = leg.to_point

        while miles_remaining > 0.01:
            if self.clocks.cycle_exhausted():
                if not self._cycle_restart():
                    return

            if self.clocks.needs_daily_reset():
                if not self._daily_reset():
                    return

            if self.clocks.needs_break():
                if not self._take_break():
                    return

            max_chunk_hrs = self.clocks.max_drive_chunk_hrs()
            if max_chunk_hrs <= 0:
                if not self._daily_reset():
                    return
                continue

            chunk_miles = min(miles_remaining, max_chunk_hrs * AVG_TRUCK_SPEED_MPH)

            # Check fuel stop
            if self._miles_since_fuel + chunk_miles >= FUEL_INTERVAL_MILES:
                fuel_miles = FUEL_INTERVAL_MILES - self._miles_since_fuel
                if fuel_miles > 0:
                    self._drive_chunk(fuel_miles, remark_prefix)
                    miles_remaining -= fuel_miles
                self._fuel_stop()
                continue

            self._drive_chunk(chunk_miles, remark_prefix)
            miles_remaining -= chunk_miles

        self._position = dest

    def _drive_chunk(self, miles: float, remark: str) -> None:
        hrs = _hours_to_drive(miles)
        if hrs <= 0:
            return

        if self.clocks.remaining_cycle_hrs() < hrs:
            needed = hrs - self.clocks.remaining_cycle_hrs()
            if needed > 0 and not self._cycle_restart():
                return

        loc = self._position.label
        self.now = _add_event(
            self.events,
            DRIVING,
            self.now,
            hrs,
            loc,
            remark,
            "DRIVE",
            miles=miles,
            lat=self._position.lat,
            lng=self._position.lng,
        )
        self.clocks.apply_drive(hrs)
        self.total_drive_hrs += hrs
        self.total_miles += miles
        self._miles_since_fuel += miles

    def _take_break(self) -> bool:
        hrs = BREAK_DURATION_MINUTES / 60
        loc = self._position.label
        self.now = _add_event(
            self.events,
            OFF_DUTY,
            self.now,
            hrs,
            loc,
            "30-minute break (§395.3(a)(3)(ii))",
            "BREAK",
            lat=self._position.lat,
            lng=self._position.lng,
        )
        self.clocks.apply_off_duty(hrs)
        self.stops.append(
            TripStop("BREAK", loc, self._position.lat, self._position.lng, self.now - timedelta(hours=hrs), "30-min break")
        )
        return True

    def _daily_reset(self) -> bool:
        hrs = MIN_OFF_DUTY_RESET_HOURS
        loc = self._position.label
        start = self.now
        self.now = _add_event(
            self.events,
            OFF_DUTY,
            self.now,
            hrs,
            loc,
            "10-hour off-duty reset (§395.3(a)(1))",
            "REST_10H",
            lat=self._position.lat,
            lng=self._position.lng,
        )
        self.clocks.apply_off_duty(hrs)
        self.clocks.on_duty = True
        self.stops.append(
            TripStop("REST", loc, self._position.lat, self._position.lng, start, "10-hour rest")
        )
        return True

    def _cycle_restart(self) -> bool:
        if self.clocks.remaining_cycle_hrs() > 0:
            return True
        hrs = CYCLE_RESTART_HOURS
        loc = self._position.label
        start = self.now
        self.now = _add_event(
            self.events,
            OFF_DUTY,
            self.now,
            hrs,
            loc,
            "34-hour cycle restart (§395.3(c))",
            "REST_34H",
            lat=self._position.lat,
            lng=self._position.lng,
        )
        self.clocks.apply_off_duty(hrs)
        self.clocks.apply_cycle_restart()
        self.clocks.on_duty = True
        self.stops.append(
            TripStop("CYCLE_RESTART", loc, self._position.lat, self._position.lng, start, "34-hour restart")
        )
        self.warnings.append("34-hour cycle restart required during trip")
        return True

    def _fuel_stop(self) -> None:
        hrs = FUEL_STOP_MINUTES / 60
        loc = self._position.label
        start = self.now
        self.now = _add_event(
            self.events,
            ON_DUTY,
            self.now,
            hrs,
            loc,
            f"Fuel stop (~{FUEL_INTERVAL_MILES} mi interval)",
            "FUEL",
            lat=self._position.lat,
            lng=self._position.lng,
        )
        self.clocks.apply_on_duty(hrs)
        self._miles_since_fuel = 0.0
        self.stops.append(
            TripStop("FUEL", loc, self._position.lat, self._position.lng, start, "Fuel stop")
        )

    def _on_duty_stop(
        self,
        hrs: float,
        location: str,
        lat: float,
        lng: float,
        remark: str,
        stop_type: str,
    ) -> None:
        if self.clocks.remaining_cycle_hrs() < hrs:
            if not self._cycle_restart():
                self.is_legal = False
                self.not_legal_reason = "Insufficient cycle hours remaining for trip completion"
                return

        start = self.now
        self.now = _add_event(
            self.events,
            ON_DUTY,
            self.now,
            hrs,
            location,
            remark,
            stop_type,
            lat=lat,
            lng=lng,
        )
        self.clocks.apply_on_duty(hrs)
        self.stops.append(TripStop(stop_type, location, lat, lng, start, remark))

    def _build_result(self) -> TripPlan:
        from .log_builder import build_log_days

        geometry: list[list[float]] = []
        legs = []
        if self.deadhead_leg:
            legs.append(self.deadhead_leg)
            geometry.extend(self.deadhead_leg.geometry)
        legs.append(self.main_leg)
        geometry.extend(self.main_leg.geometry)

        log_days = build_log_days(self.events) if self.is_legal else []

        start_at = self.events[0].start if self.events else self.now
        end_at = self.events[-1].end if self.events else self.now

        return TripPlan(
            is_legal=self.is_legal,
            not_legal_reason=self.not_legal_reason,
            start_at=start_at,
            end_at=end_at,
            total_miles=self.total_miles,
            total_drive_hours=self.total_drive_hrs,
            cycle_used_at_end=self.clocks.cycle_used_hrs,
            events=self.events,
            stops=self.stops,
            log_days=log_days,
            route_geometry=geometry,
            legs=legs,
            warnings=self.warnings,
        )
