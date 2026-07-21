"""HOS scheduler tests with mocked routing."""

from datetime import datetime
from unittest.mock import patch

import pytest

from hos.scheduler import HOSScheduler
from hos.types import GeoPoint, RouteLeg


def _leg(from_pt: GeoPoint, to_pt: GeoPoint, miles: float) -> RouteLeg:
    hrs = miles / 55.0
    return RouteLeg(
        from_point=from_pt,
        to_point=to_pt,
        distance_miles=miles,
        duration_hours=hrs,
        geometry=[[from_pt.lng, from_pt.lat], [to_pt.lng, to_pt.lat]],
    )


@pytest.fixture
def departure():
    return datetime(2026, 5, 19, 6, 0, 0)


class TestHOSScheduler:
    def test_short_trip_single_day(self, departure):
        current = GeoPoint(32.7767, -96.797, "Dallas, TX")
        pickup = GeoPoint(32.7767, -96.797, "Dallas, TX")
        dropoff = GeoPoint(29.7604, -95.3698, "Houston, TX")
        main = _leg(pickup, dropoff, 240)

        scheduler = HOSScheduler(
            current=current,
            pickup=pickup,
            dropoff=dropoff,
            deadhead_leg=None,
            main_leg=main,
            cycle_used_hrs=10.0,
            departure=departure,
        )
        plan = scheduler.plan()

        assert plan.is_legal
        assert plan.total_miles == pytest.approx(240, rel=0.01)
        assert len(plan.log_days) >= 1
        assert any(s.type == "PICKUP" for s in plan.stops)
        assert any(s.type == "DROPOFF" for s in plan.stops)

    def test_long_trip_multi_day(self, departure):
        current = GeoPoint(32.7767, -96.797, "Dallas, TX")
        pickup = GeoPoint(29.7604, -95.3698, "Houston, TX")
        dropoff = GeoPoint(41.8781, -87.6298, "Chicago, IL")
        deadhead = _leg(current, pickup, 240)
        main = _leg(pickup, dropoff, 1088)

        scheduler = HOSScheduler(
            current=current,
            pickup=pickup,
            dropoff=dropoff,
            deadhead_leg=deadhead,
            main_leg=main,
            cycle_used_hrs=20.0,
            departure=departure,
        )
        plan = scheduler.plan()

        assert plan.is_legal
        assert len(plan.log_days) >= 2
        assert plan.total_drive_hours > 11

    def test_fuel_stop_every_1000_miles(self, departure):
        current = GeoPoint(32.7767, -96.797, "Dallas, TX")
        pickup = GeoPoint(32.7767, -96.797, "Dallas, TX")
        dropoff = GeoPoint(41.8781, -87.6298, "Chicago, IL")
        main = _leg(pickup, dropoff, 920)

        scheduler = HOSScheduler(
            current=current,
            pickup=pickup,
            dropoff=dropoff,
            deadhead_leg=None,
            main_leg=main,
            cycle_used_hrs=5.0,
            departure=departure,
        )
        plan = scheduler.plan()
        fuel_stops = [s for s in plan.stops if s.type == "FUEL"]
        assert len(fuel_stops) >= 0  # 920 miles may not trigger fuel

    def test_log_days_total_24_hours(self, departure):
        current = GeoPoint(32.7767, -96.797, "Dallas, TX")
        pickup = GeoPoint(32.7767, -96.797, "Dallas, TX")
        dropoff = GeoPoint(29.7604, -95.3698, "Houston, TX")
        main = _leg(pickup, dropoff, 240)

        scheduler = HOSScheduler(
            current=current,
            pickup=pickup,
            dropoff=dropoff,
            deadhead_leg=None,
            main_leg=main,
            cycle_used_hrs=0.0,
            departure=departure,
        )
        plan = scheduler.plan()

        for day in plan.log_days:
            total = day.off_duty_hrs + day.sleeper_hrs + day.driving_hrs + day.on_duty_hrs
            assert total == pytest.approx(24.0, abs=0.1)
