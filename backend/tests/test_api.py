"""API integration tests."""

import pytest
from django.test import Client
from unittest.mock import patch, MagicMock

from hos.types import GeoPoint, RouteLeg, TripPlan
from datetime import datetime


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def mock_plan():
    plan = TripPlan(
        is_legal=True,
        not_legal_reason="",
        start_at=datetime(2026, 5, 19, 6, 0),
        end_at=datetime(2026, 5, 19, 18, 0),
        total_miles=240.0,
        total_drive_hours=4.36,
        cycle_used_at_end=25.0,
        events=[],
        stops=[],
        log_days=[],
        route_geometry=[[-96.797, 32.7767], [-95.3698, 29.7604]],
        legs=[],
    )
    return plan


class TestTripAPI:
    @patch("api.views.plan_trip")
    def test_create_trip_success(self, mock_plan_fn, client, mock_plan):
        mock_plan_fn.return_value = mock_plan
        resp = client.post(
            "/api/trips/",
            data={
                "current_location": "Dallas, TX",
                "pickup_location": "Dallas, TX",
                "dropoff_location": "Houston, TX",
                "current_cycle_used_hrs": 20.0,
            },
            content_type="application/json",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["is_legal"] is True
        assert data["total_miles"] == 240.0

    def test_create_trip_validation_error(self, client):
        resp = client.post(
            "/api/trips/",
            data={"current_location": "Dallas, TX"},
            content_type="application/json",
        )
        assert resp.status_code == 400

    def test_health(self, client):
        resp = client.get("/api/health/")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"
