"""Routing via OSRM (Open Source Routing Machine)."""

from __future__ import annotations

import logging
import math

import requests

from hos.constants import AVG_TRUCK_SPEED_MPH
from hos.types import GeoPoint, RouteLeg

logger = logging.getLogger(__name__)

OSRM_URL = "https://router.project-osrm.org/route/v1/driving"
TIMEOUT = 20
DEADHEAD_SKIP_KM = 5


def haversine_km(a: GeoPoint, b: GeoPoint) -> float:
    r = 6371
    lat1, lon1 = math.radians(a.lat), math.radians(a.lng)
    lat2, lon2 = math.radians(b.lat), math.radians(b.lng)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def route_between(from_pt: GeoPoint, to_pt: GeoPoint) -> RouteLeg:
    """Get driving route between two points."""
    url = f"{OSRM_URL}/{from_pt.lng},{from_pt.lat};{to_pt.lng},{to_pt.lat}"
    params = {"overview": "full", "geometries": "geojson", "steps": "false"}
    resp = requests.get(url, params=params, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != "Ok" or not data.get("routes"):
        # Fallback: straight-line estimate
        dist_km = haversine_km(from_pt, to_pt)
        miles = dist_km * 0.621371
        hrs = miles / AVG_TRUCK_SPEED_MPH
        return RouteLeg(
            from_point=from_pt,
            to_point=to_pt,
            distance_miles=miles,
            duration_hours=hrs,
            geometry=[[from_pt.lng, from_pt.lat], [to_pt.lng, to_pt.lat]],
        )

    route = data["routes"][0]
    miles = route["distance"] * 0.000621371
    hrs = route["duration"] / 3600
    coords = route["geometry"]["coordinates"]
    return RouteLeg(
        from_point=from_pt,
        to_point=to_pt,
        distance_miles=miles,
        duration_hours=hrs,
        geometry=coords,
    )


def should_skip_deadhead(current: GeoPoint, pickup: GeoPoint) -> bool:
    return haversine_km(current, pickup) < DEADHEAD_SKIP_KM
