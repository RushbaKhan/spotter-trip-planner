"""Geocoding via Nominatim (OpenStreetMap)."""

from __future__ import annotations

import functools
import logging
from typing import Any

import requests

from hos.types import GeoPoint

logger = logging.getLogger(__name__)

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "SpotterTripPlanner/1.0 (assessment project)"
TIMEOUT = 15


@functools.lru_cache(maxsize=256)
def geocode(query: str) -> GeoPoint:
    """Resolve a location string to lat/lng."""
    params = {
        "q": query,
        "format": "json",
        "limit": 1,
        "countrycodes": "us",
    }
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    results = resp.json()
    if not results:
        raise ValueError(f"Could not geocode location: {query}")
    r = results[0]
    return GeoPoint(lat=float(r["lat"]), lng=float(r["lon"]), label=query)


def search_locations(text: str, limit: int = 5) -> list[dict[str, Any]]:
    """Autocomplete search for US locations."""
    if len(text.strip()) < 2:
        return []
    params = {
        "q": text,
        "format": "json",
        "limit": limit,
        "countrycodes": "us",
        "addressdetails": 1,
    }
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    return [
        {
            "label": r.get("display_name", ""),
            "lat": float(r["lat"]),
            "lng": float(r["lon"]),
        }
        for r in resp.json()
    ]


def reverse_geocode(lat: float, lng: float) -> str:
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {"lat": lat, "lon": lng, "format": "json"}
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, params=params, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    return data.get("display_name", f"{lat:.4f}, {lng:.4f}")
